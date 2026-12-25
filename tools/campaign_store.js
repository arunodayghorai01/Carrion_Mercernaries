// Storage only. The caller must supply synchronous schema validation via Snapshot.decode.
window.openValeStore = function (validate, name = "carrion.vale.v1") {
    return new Promise((resolve, reject) => {
        const request = indexedDB.open(name, 1);
        request.onupgradeneeded = () => request.result.createObjectStore("campaigns");
        request.onerror = () => reject(request.error);
        request.onsuccess = () => {
            const db = request.result;
            db.onversionchange = () => db.close();
            function transaction(campaign, change) {
                return new Promise((done, fail) => {
                    if (typeof campaign !== "string" || !campaign.trim()) throw Error("Invalid campaign");
                    const tx = db.transaction("campaigns", change ? "readwrite" : "readonly");
                    const store = tx.objectStore("campaigns");
                    const read = store.get(campaign);
                    let result, error;
                    tx.oncomplete = () => done(result);
                    tx.onabort = () => fail(error || tx.error);
                    read.onsuccess = () => {
                        try {
                            const rows = read.result ?? [];
                            result = change ? change(rows) : rows;
                            if (change) store.put(result, campaign);
                        } catch (e) {
                            error = e;
                            tx.abort();
                        }
                    };
                });
            }
            resolve({
                close: () => db.close(),
                // Return newest first, including fallback revisions for independent validation.
                read: campaign => transaction(campaign),
                async write(campaign, kind, slot, body, expected = 0) {
                    if (!["quick", "manual", "auto"].includes(kind) ||
                        typeof slot !== "string" || (kind === "manual" ? !slot.trim() : slot !== ""))
                        throw Error("Invalid slot");
                    if (typeof body !== "string" || validate(body) !== true) throw Error("Invalid snapshot");
                    const rows = await transaction(campaign, old => {
                        const same = row => row.kind === kind && row.slot === slot;
                        const head = old.find(same);
                        if (kind !== "auto" && (head?.revision ?? 0) !== expected)
                            throw Error("Slot changed or overwrite not confirmed");
                        const revision = (old[0]?.revision ?? 0) + 1;
                        const row = {kind, slot, body, revision, savedUtc: new Date().toISOString()};
                        let keep = kind === "auto" ? 2 : 1;
                        return [row, ...old.filter(r => !same(r) || (keep > 0 &&
                            validate(r.body) === true && keep-- > 0))];
                    });
                    return rows[0].revision;
                }
            });
        };
    });
};
