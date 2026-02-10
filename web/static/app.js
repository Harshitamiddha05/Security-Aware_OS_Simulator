async function runSimulation(ev){
  ev.preventDefault();
  const form = ev.target;
  const data = {
    scheduler: form.scheduler.value,
    quantum: Number(form.quantum.value),
    paging_policy: form.paging_policy.value,
    num_frames: Number(form.num_frames.value),
    page_size: Number(form.page_size.value),
  };
  const processesText = form.processes.value.trim();
  try { data.processes = JSON.parse(processesText); }
  catch(err){ alert('Invalid processes JSON'); return; }

  let json;
  try {
    const res = await fetch('/api/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) {
      const errText = await res.text();
      alert('Simulation failed: ' + errText);
      return;
    }
    json = await res.json();
  } catch (e) {
    alert('Network error while running simulation');
    return;
  }

  document.getElementById('results').classList.remove('hidden');
  document.getElementById('gantt').src = json.artifacts.gantt + '?t=' + Date.now();
  document.getElementById('memmap').src = json.artifacts.memory_map + '?t=' + Date.now();

  const stats = json.stats;
  document.getElementById('stats').innerHTML = `
    <div><strong>Total Time:</strong> ${stats.total_time}</div>
    <div><strong>CPU Busy Ticks:</strong> ${stats.cpu_busy_ticks}</div>
    <div><strong>CPU Utilization:</strong> ${stats.cpu_utilization_pct}%</div>
    <div><strong>Page Faults:</strong> ${stats.page_faults}</div>
    <div><strong>Encrypted Swaps:</strong> ${stats.swaps_encrypted}</div>
  `;

  const logText = (json.logs?.events || []).map(e => `[${e.category}] ${e.message}`).join('\n');
  document.getElementById('logs').textContent = logText;
}

window.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('sim-form');
  form.addEventListener('submit', runSimulation);
});
