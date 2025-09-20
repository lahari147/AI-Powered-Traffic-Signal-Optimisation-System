/* static/script.js
   Front‑end controller for Junction A:
   1.  Fetches result array from Flask (/check-connection) → [sideIndex, seconds]
   2.  Runs one green‑yellow‑red cycle for that side
   3.  POSTs /ack so the backend can compute the next cycle
   4.  Reloads the page to fetch the next result
*/

document.addEventListener('DOMContentLoaded', async () => {
    try {
        /* ── 1. get latest result array ─────────────────────────────── */
        const res   = await fetch('/check-connection');
        const data  = await res.json();

        if (data.status !== 'connected' || !Array.isArray(data.result_array)) {
            console.error('Backend error or result_array missing');
            return;
        }

        const [directionIndex, greenSeconds] = data.result_array;   // e.g. [1, 13]
        const greenTime       = greenSeconds * 1000;                // → ms

        /* ── 2. mapping helpers ─────────────────────────────────────── */
        const junctionIds = ['junction-b', 'junction-c', 'junction-d', 'junction-e'];
        const greenJunction = junctionIds[directionIndex];
        const yellowDuration = 2000;  // 2 s

        function els(junction) {
            return {
                red:       document.querySelector(`#${junction} .red`),
                yellow:    document.querySelector(`#${junction} .yellow`),
                green:     document.querySelector(`#${junction} .green`),
                countdown: document.getElementById(`countdown-${junction.slice(-1)}`)
            };
        }

        function setLight(junction, colour) {
            const e = els(junction);
            ['red', 'yellow', 'green'].forEach(c => e[c].classList.remove('active'));
            e[colour].classList.add('active');
        }

        function countdown(junction, ms) {
            const e = els(junction).countdown;
            let remaining = ms / 1000;
            e.textContent = `${remaining}s`;
            const iv = setInterval(() => {
                remaining -= 1;
                e.textContent = `${remaining}s`;
                if (remaining <= 0) { clearInterval(iv); e.textContent = ''; }
            }, 1000);
        }

        /* ── 3. run one cycle ───────────────────────────────────────── */
        async function runCycle() {
            // start with all reds
            junctionIds.forEach(id => setLight(id, 'red'));

            // green phase
            setLight(greenJunction, 'green');
            countdown(greenJunction, greenTime);
            await new Promise(r => setTimeout(r, greenTime));

            // yellow phase
            setLight(greenJunction, 'yellow');
            await new Promise(r => setTimeout(r, yellowDuration));

            // back to red
            setLight(greenJunction, 'red');

            /* ── 4. notify backend & reload page ─────────────────── */
            await fetch('/ack', { method: 'POST' });
            location.reload();     // fetch next result_array
        }

        runCycle();

    } catch (err) {
        console.error('Front‑end error:', err);
    }
});
