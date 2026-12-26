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
                        if ((kind !== "auto" || arguments.length >= 5) && (head?.revision ?? 0) !== expected)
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

// Python validates the candidate and retained bodies before authorizing a write.
// Only JSON crosses the Pygbag boundary. No snapshot text is evaluated.
window.valeQuick = async function (raw) {
    const {id, body, valid, expected, transfer, kind = "quick"} = JSON.parse(raw);
    if (transfer) return window.valeTransfer(id, transfer, body);
    let db;
    try {
        if (!["auto", "quick"].includes(kind)) throw Error("Invalid slot");
        const allowed = new Set(valid);
        db = await openValeStore(value => allowed.has(value));
        const result = body === undefined
            ? (await db.read("vale")).filter(r => r.kind === kind && r.slot === "")
            : await db.write("vale", kind, "", body, expected);
        window.valeReply = JSON.stringify({id, result});
    } catch {
        window.valeReply = JSON.stringify({id, error: true});
    } finally {
        db?.close();
    }
};

window.valeTransfer = function (id, action, body) {
    const dialog = document.createElement("dialog");
    let url;
    function finish(result, error = false) {
        if (!dialog.isConnected) return;
        dialog.close();
        dialog.remove();
        if (url) setTimeout(() => URL.revokeObjectURL(url), 1000);
        window.valeReply = JSON.stringify({id, result, error});
    }
    document.body.append(dialog);
    try {
        dialog.style.cssText = "background:#211f19;color:#f4dfb0;border:2px solid #c6a15a;padding:24px";
        const title = document.createElement("h2");
        title.textContent = "Blackwater Vale";
        title.style.marginTop = "0";
        const cancel = document.createElement("button");
        cancel.textContent = "Cancel";
        cancel.onclick = () => finish(null);
        dialog.oncancel = event => { event.preventDefault(); finish(null); };
        dialog.append(title);
        if (action === "export") {
            const link = document.createElement("a");
            url = URL.createObjectURL(new Blob([body], {type: "application/json"}));
            link.href = url;
            link.download = "blackwater-vale.json";
            link.textContent = "Download campaign JSON";
            link.style.color = "#f4dfb0";
            link.onclick = () => setTimeout(() => finish("download"), 0);
            dialog.append(link);
        } else {
            const input = document.createElement("input");
            input.type = "file";
            input.accept = ".json,application/json";
            input.onchange = async () => {
                try {
                    const file = input.files[0];
                    if (!file || file.size >= 200000) return finish(null, true);
                    const bytes = await file.arrayBuffer();
                    finish(new TextDecoder("utf-8", {fatal: true, ignoreBOM: true}).decode(bytes));
                } catch { finish(null, true); }
            };
            dialog.append(input);
        }
        dialog.append("   ", cancel);
        dialog.showModal();
    } catch { finish(null, true); }
};
