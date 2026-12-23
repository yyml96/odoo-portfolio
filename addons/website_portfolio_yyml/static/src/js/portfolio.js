/* Portfolio interactions: the purchase order, the access list, the session filter, the
 * screenshot viewer, the contents list of a note and the contact button in the phone header.
 *
 * No framework and no imports, so the same file runs from the module's asset bundle and
 * as body code on Odoo Online. All wording lives in the pages (editable, translatable);
 * this script only shows, hides, counts and formats.
 */
(() => {
    "use strict";

    // The website builder shows the page in a frame and saves what it finds there,
    // so leave the markup untouched when the page is open in the backend.
    const inBuilder = (() => {
        try {
            return window.self !== window.top && !!window.top.document.querySelector(".o_website_preview, .o_web_client");
        } catch {
            return false;
        }
    })();
    if (inBuilder) {
        return;
    }

    const finnish = (document.documentElement.lang || "en").toLowerCase().startsWith("fi");
    const locale = finnish ? "fi-FI" : "en-GB";
    const one = (selector, root = document) => root.querySelector(selector);
    const all = (selector, root = document) => [...root.querySelectorAll(selector)];
    const texts = (attribute, root) =>
        Object.fromEntries(all(`[data-${attribute}]`, root).map((el) => [el.dataset[attribute], el.textContent.trim()]));
    const element = (tag, className, text) => {
        const el = document.createElement(tag);
        if (className) el.className = className;
        if (text !== undefined) el.textContent = text;
        return el;
    };
    const dollars = new Intl.NumberFormat(finnish ? "fi-FI" : "en-US", { style: "currency", currency: "USD" });
    const lists = new Intl.ListFormat(locale); // "A, B and C"
    // "2021-07-16" or, when only the month is known, "2021-07"
    const shortDate = (value) =>
        new Date(`${value.padEnd(10, "-01")}T12:00`).toLocaleDateString(locale, value.length > 7 ? { day: "numeric", month: "short", year: "numeric" } : { month: "long", year: "numeric" });

    // When a visitor comes back to the page, the browser restores their choices after this script has run
    const restored = (root, update) =>
        window.addEventListener("pageshow", () => one("input:checked:not([checked])", root) && update());

    /* Purchase order --------------------------------------------------------------
     * The two statuses are worked out the way Odoo 20 does it:
     *   receipt_status  purchase_stock, purchase.order._compute_receipt_status
     *   invoice_status  purchase, purchase.order._get_invoiced (bill what was received)
     * An uploaded bill starts as a draft for everything that was received and not billed yet.
     * As in Odoo, "Upload Bill" is there on every confirmed order, also when there is nothing to bill.
     */
    function order(root) {
        const views = { order: one('[data-view="order"]', root), receipt: one('[data-view="receipt"]', root) };
        const lines = all("[data-line]", root).map((row) => ({
            id: row.dataset.line,
            row,
            ordered: Number(row.dataset.qty),
            price: Number(row.dataset.price),
        }));
        const notes = texts("note", root);
        const words = texts("w", root);
        const say = one(".o_pf_say", root);
        const ask = one("[data-ask]", root);
        const button = (name) => one(`[data-do="${name}"]`, root);
        const input = (id) => one(`input[name="${id}"]`, views.receipt);
        const FIRST_DELIVERY = { screens: 12, flipovers: 10 };
        const firstReceipt = Number(one("[data-receipt-name]", root).textContent.split("/").pop());
        const sum = (list) => list.reduce((total, value) => total + value, 0);
        const count = (qty) => sum(Object.values(qty));

        let confirmed, receipts, bills, view;

        const received = (id) => sum(receipts.filter((r) => r.done).map((r) => r.qty[id] || 0));
        const billed = (id) => sum(bills.map((b) => b.qty[id] || 0));
        const openReceipt = () => receipts.find((r) => !r.done);
        // The note for the open receipt. The story of the 12 screens only fits until you change the numbers
        const counting = () => {
            const { typed } = openReceipt();
            if (receipts.length > 1) return "receivingrest";
            return typed && lines.some(({ id }) => typed[id] !== FIRST_DELIVERY[id]) ? "again" : "receiving";
        };

        function receiptStatus() {
            if (!receipts.length) return "none";
            const done = receipts.filter((r) => r.done).length;
            return done === receipts.length ? "full" : done ? "partial" : "pending";
        }
        function billingStatus() {
            if (!confirmed) return "no";
            if (lines.some((line) => received(line.id) - billed(line.id) !== 0)) return "to invoice";
            return bills.length ? "invoiced" : "no";
        }

        function addReceipt(demand) {
            const number = String(firstReceipt + receipts.length).padStart(5, "0");
            receipts.push({ name: `WH/IN/${number}`, demand, qty: {}, done: false });
        }
        function addBill() {
            const qty = Object.fromEntries(lines.map((line) => [line.id, received(line.id) - billed(line.id)]));
            const untaxed = sum(lines.map((line) => qty[line.id] * line.price));
            bills.push({ qty, total: Math.round(untaxed * 115) / 100 });
        }

        const mark = (el) => {
            el.classList.remove("is-new");
            void el.offsetWidth; // restart the animation
            el.classList.add("is-new");
        };
        function setText(el, value) {
            if (el.textContent !== String(value)) {
                el.textContent = value;
                mark(el);
            }
        }
        function setStatus(field, value) {
            for (const el of all(`[data-field="${field}"] [data-when]`, root)) {
                const show = el.dataset.when === value;
                if (show && el.hidden) mark(el);
                el.hidden = !show;
            }
        }
        function setSlips(slot, documents) {
            const holder = one(`[data-slot="${slot}"]`, root);
            const slips = all(".o_pf_slip", holder);
            slips.slice(documents.length).forEach((slip) => slip.remove());
            documents.forEach(([name, detail], index) => {
                let slip = slips[index];
                if (!slip) {
                    slip = element("div", "o_pf_slip");
                    slip.append(element("p"), element("p"));
                    holder.append(slip);
                }
                slip.children[0].textContent = name.replaceAll("/", "/\u200b"); // may wrap after a slash
                slip.children[1].textContent = detail;
            });
            holder.classList.toggle("is-made", documents.length > 0);
        }

        function render() {
            const open = openReceipt();
            const billing = billingStatus();
            const finished = confirmed && !open && billing === "invoiced";
            root.classList.toggle("is-rfq", !confirmed);
            for (const part of views.receipt.children) part.inert = part !== ask && !ask.hidden; // as behind Odoo's own dialog
            for (const [name, el] of Object.entries(views)) el.classList.toggle("is-off", name !== view);
            for (const el of all("[data-state]", root)) {
                const on = (el.dataset.state === "purchase") === confirmed;
                el.classList.toggle("is-on", on);
                if (on) el.setAttribute("aria-current", "step");
                else el.removeAttribute("aria-current");
            }
            setStatus("receipt", receiptStatus());
            setStatus("billing", billing);
            for (const line of lines) {
                setText(one('[data-n="received"]', line.row), received(line.id));
                setText(one('[data-n="billed"]', line.row), billed(line.id));
            }
            button("confirm").hidden = confirmed;
            button("receive").hidden = !open;
            button("bill").hidden = !confirmed || finished;
            for (const [name, next] of [["receive", billing !== "to invoice"], ["bill", billing === "to invoice"]]) {
                button(name).classList.toggle("btn-primary", next);
                button(name).classList.toggle("btn-secondary", !next);
            }
            for (const el of [button("restart"), ...all("[data-end]", root)]) el.hidden = !finished;
            const slip = (r) => {
                const items = count(r.done ? r.qty : r.demand);
                return [r.name, `${r.done ? words.done : words.ready}, ${items} ${items === 1 ? words.piece : words.pieces}`];
            };
            setSlips("receipt", receipts.slice(0, 1).map(slip));
            setSlips("backorder", receipts.slice(1).map(slip));
            setSlips("bill", bills.map((b) => [words.draft, dollars.format(b.total)]));
        }
        function tell(note) {
            const latest = receipts.at(-1);
            say.textContent = latest ? notes[note].replace(/WH\/IN\/\d+/, latest.name) : notes[note];
        }
        // The button that was pressed often disappears, so hand the focus to the next one,
        // and bring the new question or note into view when it is off screen
        function focusNext() {
            const next =
                view === "receipt"
                    ? one(ask.hidden ? '[type="submit"]' : '[data-do="backorder"]', views.receipt)
                    : one(".btn-primary:not([hidden])", views.order);
            next?.focus({ preventScroll: true });
            // A question is only clear together with the note above it, so show both where they fit
            const target = ask.hidden ? say : ask;
            const top = say.getBoundingClientRect().top;
            const bottom = target.getBoundingClientRect().bottom;
            const fits = bottom - top <= window.innerHeight - 72;
            if (top < 70 || bottom > window.innerHeight) (fits ? say : target).scrollIntoView({ block: fits ? "start" : "end" });
        }

        function openForm() {
            const receipt = openReceipt();
            one("[data-receipt-name]", root).textContent = receipt.name;
            for (const row of all("[data-count]", views.receipt)) {
                const id = row.dataset.count;
                const demand = receipt.demand[id] || 0;
                row.hidden = !demand;
                one('[data-n="demand"]', row).textContent = demand;
                input(id).value = receipt.typed?.[id] ?? (receipts.length === 1 ? FIRST_DELIVERY[id] : demand);
            }
            ask.hidden = true;
            view = "receipt";
        }
        function readCounts() {
            const receipt = openReceipt();
            const qty = {};
            for (const id of Object.keys(receipt.demand)) {
                const typed = Math.floor(Number(input(id).value));
                qty[id] = Math.min(Math.max(Number.isFinite(typed) ? typed : 0, 0), Number(input(id).max));
                input(id).value = qty[id];
            }
            return qty;
        }
        function closeReceipt(keepRest) {
            const receipt = openReceipt();
            receipt.done = true;
            const rest = Object.fromEntries(
                Object.entries(receipt.demand).map(([id, demand]) => [id, demand - receipt.qty[id]]).filter(([, left]) => left > 0)
            );
            if (keepRest) addReceipt(rest);
            view = "order";
            ask.hidden = true;
        }

        const actions = {
            confirm() {
                confirmed = true;
                addReceipt(Object.fromEntries(lines.map((line) => [line.id, line.ordered])));
                return "confirmed";
            },
            receive() {
                openForm();
                return counting();
            },
            validate() {
                const receipt = openReceipt();
                const wasBilled = billingStatus() === "invoiced";
                receipt.qty = readCounts();
                ask.hidden = true;
                if (!count(receipt.qty)) return "zero";
                if (Object.entries(receipt.demand).some(([id, demand]) => receipt.qty[id] < demand)) {
                    ask.hidden = false;
                    return "ask";
                }
                closeReceipt(false);
                // Odoo takes in more than was ordered
                if (Object.entries(receipt.demand).some(([id, demand]) => receipt.qty[id] > demand)) return "over";
                return receipts.length === 1 ? "allin" : wasBilled ? "rest" : "resttogether";
            },
            backorder() {
                closeReceipt(true);
                return "backorder";
            },
            nobackorder() {
                closeReceipt(false);
                return "nobackorder";
            },
            discard() {
                openReceipt().typed = readCounts();
                ask.hidden = true;
                return counting();
            },
            back() {
                openReceipt().typed = readCounts(); // Odoo saves the form when you leave it
                view = "order";
                return receipts.length === 1 ? "confirmed" : billingStatus() === "to invoice" ? "backorder" : "billpart";
            },
            bill() {
                if (billingStatus() !== "to invoice") return "early";
                addBill();
                if (openReceipt()) return "billpart";
                if (lines.some((line) => billed(line.id) > line.ordered)) return "overbilled";
                return lines.every((line) => billed(line.id) === line.ordered) ? "done" : "short";
            },
            restart() {
                reset();
                return "start";
            },
        };
        function run(name) {
            const note = actions[name]();
            render();
            tell(note);
            focusNext();
        }
        function reset() {
            confirmed = false;
            receipts = [];
            bills = [];
            view = "order";
            ask.hidden = true;
        }

        // Keep the paper still: give the note the height of the longest one
        function fit() {
            const probe = say.cloneNode();
            probe.removeAttribute("aria-live");
            probe.style.cssText = `position:absolute;visibility:hidden;min-height:0;width:${say.clientWidth}px`;
            say.after(probe);
            const heights = Object.values(notes).map((text) => {
                probe.textContent = text;
                return probe.offsetHeight;
            });
            probe.remove();
            say.style.minHeight = `${Math.max(...heights)}px`;
        }

        root.addEventListener("click", (event) => {
            // The buttons change in place, so the second half of a double click would take the next step too
            if (event.detail > 1 && !event.target.closest("[data-step]")) {
                event.preventDefault();
                return;
            }
            const target = event.target.closest("button");
            if (!target) return;
            if (target.dataset.do) run(target.dataset.do);
            if (target.dataset.step) {
                const field = one("input", target.parentElement);
                field.value = Math.min(Math.max(Number(field.value) + Number(target.dataset.step), 0), Number(field.max));
            }
        });
        // Browsers without "inert" leave the form behind the question open: there a new number takes the question back
        if (!("inert" in HTMLElement.prototype)) {
            for (const type of ["input", "click"]) {
                views.receipt.addEventListener(type, (event) => event.target.closest(".o_pf_step") && (ask.hidden = true));
            }
        }
        // Nor does a held Enter key run through the whole order
        root.addEventListener("keydown", (event) => event.repeat && event.key === "Enter" && event.preventDefault());
        views.receipt.addEventListener("submit", (event) => {
            event.preventDefault();
            run("validate");
        });

        all("[data-money]", root).forEach((el) => (el.textContent = dollars.format(el.dataset.money)));
        views.receipt.hidden = false;
        reset();
        root.classList.add("is-live");
        render();
        fit();
        document.fonts?.ready.then(fit);
        let width = say.clientWidth;
        new ResizeObserver(() => {
            if (say.clientWidth !== width) {
                width = say.clientWidth;
                fit();
            }
        }).observe(root);
    }

    /* Access list ------------------------------------------------------------------
     * ir.access in Odoo 20: the permissions of all the user's groups add up. A line without
     * a group is a restriction, which binds everyone. No matching permission means no access.
     */
    function access(root) {
        const form = one(".o_pf_pick", root);
        const verdict = one(".o_pf_verdict", root);
        const rows = all("tr[data-group]", root);
        const words = texts("w", root);
        const heads = all("th[aria-label]", root);
        const everyone = rows.find((row) => row.dataset.group === "everyone");
        const permissions = rows.filter((row) => row !== everyone);

        function update() {
            const choice = new FormData(form);
            const groups = choice.get("pf-person").split(" ");
            const action = choice.get("pf-action");
            const elsewhere = choice.get("pf-order") === "other";

            const mine = permissions.filter((row) => groups.includes(row.dataset.group));
            const having = mine.filter((row) => row.dataset.ops.includes(action));
            const granting = having.filter((row) => row.dataset.group !== "portal" || !elsewhere);
            const allowed = granting.length > 0 && !elsewhere;

            let reason = "why-none";
            if (allowed) reason = action === "d" ? "why-delete" : "why-yes";
            else if (granting.length) reason = "why-company";
            else if (having.length) reason = "why-portal";

            const names = (list) => ` ${lists.format(list.map((row) => one("th", row).textContent.trim().replace(" / ", "\u00a0/\u00a0")))}.`;
            let why = words[reason];
            if (reason === "why-yes") why += names(granting);
            if (reason === "why-none") why += names(permissions.filter((row) => row.dataset.ops.includes(action)));
            one(".o_pf_answer", verdict).textContent = words[`${allowed ? "yes" : "no"}-${action}`];
            one(".o_pf_why", verdict).textContent = why;
            verdict.classList.toggle("is-yes", allowed);
            verdict.classList.toggle("is-no", !allowed);

            for (const row of rows) {
                row.classList.toggle("is-mine", row === everyone || mine.includes(row));
                row.classList.toggle("is-yes", granting.includes(row));
                row.classList.toggle("is-no", reason === "why-company" ? row === everyone : reason === "why-portal" && having.includes(row));
                all("[data-op]", row).forEach((cell) => cell.classList.toggle("is-asked", cell.dataset.op === action));
            }
            heads.forEach((head, index) => head.classList.toggle("is-asked", "crud"[index] === action));
        }
        // On a phone or in a low window the answer is below the choices: bring it in, with as much
        // of the reason as fits while the choice stays in view
        form.addEventListener("change", (event) => {
            update();
            const answer = one(".o_pf_answer", verdict);
            const height = answer.getBoundingClientRect().bottom - event.target.closest("label").getBoundingClientRect().top;
            const room = window.innerHeight - 64 - height; // 64: the header
            if (room > 0) {
                answer.style.scrollMarginBottom = `${Math.min(room, 96)}px`;
                answer.scrollIntoView({ block: "nearest" });
            }
        });
        form.addEventListener("submit", (event) => event.preventDefault());
        root.classList.add("is-live");
        update();
        restored(root, update);
    }

    /* Copy the e-mail address ----------------------------------------------------------- */
    function copy(root) {
        const button = one("button", root);
        const status = one('[role="status"]', root);
        if (!navigator.clipboard) return;
        button.hidden = false;
        button.addEventListener("click", async () => {
            await navigator.clipboard.writeText(one("[data-copy]", root).textContent.trim());
            status.hidden = false;
            setTimeout(() => (status.hidden = true), 3000);
        });
    }

    /* Filter the list of sessions --------------------------------------------------------- */
    function sessions(root) {
        const rows = all("[data-topic]", root);
        const update = () => {
            const topic = one("input:checked", root).value;
            rows.forEach((row) => (row.hidden = topic !== "all" && row.dataset.topic !== topic));
            one("[data-shown]", root).textContent = rows.filter((row) => !row.hidden).length;
        };
        root.addEventListener("change", update);
        root.classList.add("is-live");
        update();
        restored(root, update);
    }

    /* Screenshot viewer ----------------------------------------------------------------------- */
    function lightbox(links) {
        const label = finnish
            ? { close: "Sulje", previous: "Edellinen", next: "Seuraava", swipe: "Pyyhkäise kuvaa sivulle, niin näet loput." }
            : { close: "Close", previous: "Previous", next: "Next", swipe: "Swipe the picture sideways to see the rest." };
        const dialog = element("dialog", "o_pf_lightbox");
        const figure = element("figure");
        const picture = element("img");
        picture.alt = "";
        const caption = element("figcaption");
        caption.id = "o_pf_lightbox_text";
        caption.setAttribute("aria-live", "polite");
        dialog.setAttribute("aria-labelledby", caption.id);
        const bar = element("nav");
        const [previous, close, next] = ["previous", "close", "next"].map((name) => {
            const button = element("button", "", label[name]);
            button.type = "button";
            return button;
        });
        const hint = element("p", "o_pf_swipe", label.swipe);
        figure.append(picture, caption);
        bar.append(previous, close, next);
        dialog.append(figure, hint, bar);
        document.body.append(dialog);

        let group = [];
        let index = 0;
        const show = (position) => {
            index = (position + group.length) % group.length;
            const link = group[index];
            const text = link.title || one("img", link)?.alt || link.textContent.trim();
            picture.src = link.href;
            picture.alt = text;
            caption.textContent = group.length > 1 ? `${text} (${index + 1}/${group.length})` : text;
        };
        // A phone shows a part of the picture: start where the thing is that the caption names, also after turning the phone
        const place = () => {
            hint.hidden = figure.scrollWidth - figure.clientWidth < 8;
            figure.scrollLeft = figure.scrollWidth * (group[index].dataset.from ?? 0);
        };
        picture.addEventListener("load", place);
        let width = 0;
        new ResizeObserver(() => {
            if (dialog.open && figure.clientWidth !== width) {
                width = figure.clientWidth;
                place();
            }
        }).observe(figure);
        for (const link of links) {
            link.addEventListener("click", (event) => {
                if (event.ctrlKey || event.metaKey || event.shiftKey) return;
                event.preventDefault();
                group = links.filter((other) => other.dataset.shot === link.dataset.shot);
                previous.hidden = next.hidden = group.length < 2;
                show(group.indexOf(link));
                dialog.showModal();
                close.focus();
            });
        }
        previous.addEventListener("click", () => show(index - 1));
        next.addEventListener("click", () => show(index + 1));
        close.addEventListener("click", () => dialog.close());
        dialog.addEventListener("click", (event) => !event.target.closest("img, figcaption, nav") && dialog.close());
        dialog.addEventListener("keydown", (event) => {
            // The Enter key that opened the picture may still be down, and the focus is on Close by now
            if (event.repeat && event.key === "Enter") event.preventDefault();
            if (group.length < 2) return;
            if (event.key === "ArrowLeft") show(index - 1);
            if (event.key === "ArrowRight") show(index + 1);
        });
    }

    // A link to a section of the page you are on would leave Odoo's phone menu open over it
    function phoneMenu(menu) {
        // Named, and able to take the focus when it opens, so that Escape closes it at once
        menu.tabIndex = -1;
        menu.setAttribute("aria-label", finnish ? "Valikko" : "Menu");
        menu.addEventListener("click", (event) => {
            // Asks for the target, not the text of the address: Odoo rewrites that during the click
            if (event.target.closest("a[href]")?.hash) one('[data-bs-dismiss="offcanvas"]', menu)?.click();
        });
    }

    // The contents list of a note: Odoo scrolls before its header has settled, which can leave the heading behind it
    function contents() {
        document.addEventListener("click", (event) => {
            const link = event.target.closest?.(".o_wblog_toc_link");
            const heading = link && document.getElementById(link.hash.slice(1));
            if (!heading) return;
            event.preventDefault();
            event.stopPropagation();
            heading.tabIndex = -1; // so that the Tab key goes on from there
            heading.focus({ preventScroll: true });
            heading.style.scrollMarginTop = "1.5rem";
            heading.scrollIntoView();
        }, true);
    }

    // On a phone Odoo hides the header button in the menu, and leaves a place for buttons beside it empty
    function phoneContact() {
        const place = one(".o_header_mobile_buttons_wrap");
        const contact = one("header .btn_cta");
        if (!place || !contact || place.children.length) return;
        const item = element("li");
        item.append(contact.cloneNode(true));
        place.append(item);
    }

    // Links glide to a section, but only from the first click on. A page that opens at a section
    // has to jump there: Odoo's header moves the page once while it starts, which stops a glide halfway
    function glide() {
        for (const type of ["pointerdown", "keydown"]) {
            window.addEventListener(type, () => document.documentElement.classList.add("o_pf_glide"), { once: true });
        }
    }

    function start() {
        glide();
        all(".offcanvas.o_navbar_mobile").forEach(phoneMenu);
        phoneContact();
        contents();
        for (const time of all(".o_pf_sessions time")) time.textContent = shortDate(time.dateTime);
        const parts = { order, access, copy, sessions };
        for (const root of all("[data-pf]")) parts[root.dataset.pf]?.(root);
        document.documentElement.classList.add("o_pf_js"); // the early script takes it back when this one is late
        const shots = all("a[data-shot]");
        if (shots.length && "HTMLDialogElement" in window) lightbox(shots);
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
    else start();
})();
