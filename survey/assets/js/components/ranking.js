/* Ranking question: tap in order of preference (change ranking-tap-order, #817).
 *
 * The ranking starts empty and the items wait in the pool, shuffled per page
 * view so no option gets a head start. Selecting a pool item (tap, click,
 * Enter/Space — items are buttons) puts it in the next place; selecting a
 * ranked item returns it. When one item is left after a pool selection it
 * places itself. Hidden inputs exist only for a COMPLETE ranking, written in
 * rank order into [data-ranking-inputs]: an untouched or partial ranking
 * submits nothing, which is what the shell's required check and the server's
 * permutation check already understand.
 *
 * Initialised on load and after every htmx swap, because sections are swapped
 * in without a page load; map pop-ups call window.initRanking themselves and
 * restore a stored ranking with window.setRanking.
 */
(function () {
    'use strict';

    function parts(block) {
        return {
            ranked: block.querySelector('[data-ranking-ranked]'),
            pool: block.querySelector('[data-ranking-pool]'),
            none: block.querySelector('[data-ranking-none]'),
            reset: block.querySelector('[data-ranking-reset]'),
            inputs: block.querySelector('[data-ranking-inputs]'),
            status: block.querySelector('[data-ranking-status]')
        };
    }

    function items(list) {
        return Array.prototype.slice.call(list.querySelectorAll('.ranking__item'));
    }

    function label(item) {
        var el = item.querySelector('.ranking__label');
        return el ? el.textContent.trim() : '';
    }

    function announce(block, template, item, n) {
        var p = parts(block);
        if (!p.status || !template) return;
        p.status.textContent = template.replace('{item}', label(item)).replace('{n}', n || '');
    }

    // Repaint ranks and states, and write the inputs when (and only when)
    // every item is ranked.
    function sync(block) {
        var p = parts(block);
        var ranked = items(p.ranked);
        var pooled = items(p.pool);
        ranked.forEach(function (item, i) {
            item.classList.add('is-ranked');
            item.querySelector('[data-ranking-rank]').textContent = i + 1;
        });
        pooled.forEach(function (item) {
            item.classList.remove('is-ranked');
            item.querySelector('[data-ranking-rank]').textContent = '';
        });
        if (p.none) p.none.hidden = ranked.length > 0;
        if (p.reset) p.reset.hidden = ranked.length === 0;
        p.ranked.hidden = ranked.length === 0;
        p.pool.hidden = pooled.length === 0;

        p.inputs.replaceChildren();
        if (pooled.length === 0 && ranked.length > 0) {
            var name = block.dataset.name;
            ranked.forEach(function (item) {
                var input = document.createElement('input');
                input.type = 'hidden';
                input.name = name;
                input.value = item.dataset.code;
                p.inputs.appendChild(input);
            });
        }
    }

    // After a respondent action only (not on init or restore): tell whoever
    // listens for answers on the form that this one changed.
    function changed(block) {
        sync(block);
        block.dispatchEvent(new Event('change', { bubbles: true }));
    }

    function rank(block, item) {
        var p = parts(block);
        p.ranked.appendChild(item.parentNode);
        var left = items(p.pool);
        if (left.length === 1) p.ranked.appendChild(left[0].parentNode);   // the last one places itself
        changed(block);
        announce(block, block.dataset.msgRanked, item, items(p.ranked).indexOf(item) + 1);
        var next = items(p.pool)[0];
        (next || item).focus();
    }

    function unrank(block, item) {
        var p = parts(block);
        p.pool.appendChild(item.parentNode);
        changed(block);
        announce(block, block.dataset.msgRemoved, item);
        item.focus();
    }

    function startOver(block) {
        var p = parts(block);
        items(p.ranked).forEach(function (item) { p.pool.appendChild(item.parentNode); });
        changed(block);
        var first = items(p.pool)[0];
        if (first) first.focus();
    }

    function shuffle(list) {
        var rows = Array.prototype.slice.call(list.children);
        for (var i = rows.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var tmp = rows[i]; rows[i] = rows[j]; rows[j] = tmp;
        }
        rows.forEach(function (row) { list.appendChild(row); });
    }

    function init(block) {
        if (block.dataset.rankingReady === '1') return;
        var p = parts(block);
        if (!p.ranked || !p.pool || !p.inputs) return;
        block.dataset.rankingReady = '1';

        if (items(p.ranked).length === 0) shuffle(p.pool);

        block.addEventListener('click', function (e) {
            if (e.target.closest('[data-ranking-reset]')) {
                e.preventDefault();
                startOver(block);
                return;
            }
            var item = e.target.closest('.ranking__item');
            if (!item || !block.contains(item)) return;
            e.preventDefault();
            if (p.ranked.contains(item)) unrank(block, item);
            else rank(block, item);
        });

        sync(block);
    }

    function initAll(root) {
        (root || document).querySelectorAll('[data-ranking]').forEach(init);
    }

    /* Put a stored ranking back (map pop-ups, whose restore loops cannot set
     * inputs that do not exist yet). Returns true when `root` holds a ranking
     * named `name`, so the caller skips its generic restore. Codes that do not
     * make a full permutation leave the ranking empty. */
    function setRanking(root, name, codes) {
        if (!root) return false;
        var block = null;
        root.querySelectorAll('[data-ranking]').forEach(function (b) {
            if (b.dataset.name === name) block = b;
        });
        if (!block) return false;
        var p = parts(block);
        if (!p.ranked || !p.pool) return true;
        var all = items(p.ranked).concat(items(p.pool));
        var byCode = {};
        all.forEach(function (item) { byCode[item.dataset.code] = item; });
        var wanted = (codes || []).map(String);
        var complete = wanted.length === all.length && wanted.every(function (c) { return byCode[c]; }) &&
            new Set(wanted).size === wanted.length;
        all.forEach(function (item) { p.pool.appendChild(item.parentNode); });
        if (complete) wanted.forEach(function (c) { p.ranked.appendChild(byCode[c].parentNode); });
        init(block);
        sync(block);
        return true;
    }

    window.initRanking = initAll;
    window.setRanking = setRanking;

    // Listened for on document, not document.body: this file is loaded from
    // <head>, where body does not exist yet. htmx events bubble up to
    // document either way.
    document.addEventListener('DOMContentLoaded', function () { initAll(document); });
    document.addEventListener('htmx:afterSwap', function (e) { initAll(e.target); });
})();
