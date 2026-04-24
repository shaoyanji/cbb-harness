const $ = id => document.getElementById(id);

const inputs = {
  warmth:     { el: $('warmth'),     display: $('v-warmth'),     scale: v => (v/100).toFixed(2) },
  temp:       { el: $('temp'),       display: $('v-temp'),       scale: v => (v/10).toFixed(1) },
  pulse:      { el: $('pulse'),      display: $('v-pulse'),      scale: v => v },
  stress:     { el: $('stress'),     display: $('v-stress'),     scale: v => (v/100).toFixed(2) },
  tension:    { el: $('tension'),    display: $('v-tension'),    scale: v => (v/100).toFixed(2) },
  mood:       { el: $('mood'),       display: $('v-mood'),       scale: v => (v/100).toFixed(2) },
  energy:     { el: $('energy'),     display: $('v-energy'),     scale: v => (v/100).toFixed(2) },
  sleep:      { el: $('sleep'),      display: $('v-sleep'),      scale: v => (v/100).toFixed(2) },
  digestion:  { el: $('digestion'),  display: $('v-digestion'),  scale: v => (v/100).toFixed(2) },
};

Object.values(inputs).forEach(cfg => {
  cfg.el.addEventListener('input', () => {
    cfg.display.textContent = cfg.scale(cfg.el.value);
  });
});

async function post(path, body) {
  const res = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return res.json();
}

function renderHexagram(bits) {
  const container = $('hex-lines');
  container.innerHTML = '';
  for (let i = 0; i < 6; i++) {
    const line = document.createElement('div');
    line.className = bits[i] ? 'hex-line yang' : 'hex-line yin';
    if (!bits[i]) {
      line.innerHTML = '<span></span><span></span>';
    }
    container.appendChild(line);
  }
}

function bifurcationLabel(level) {
  const labels = ['Equilibrium', 'First Bifurcation', 'Complex States', 'Chaotic Regime'];
  return labels[level] || 'Unknown';
}

function render(data) {
  const viz = data.visualization_data;
  const rec = data.recommendation;

  // Polarity
  $('val-yang').textContent = viz.polarity_vector.yang.toFixed(2);
  $('bar-yang').style.width = (viz.polarity_vector.yang * 100) + '%';
  $('val-yin').textContent = viz.polarity_vector.yin.toFixed(2);
  $('bar-yin').style.width = (viz.polarity_vector.yin * 100) + '%';

  // 8 Criteria
  $('val-extima').textContent = viz.eight_criteria.extima.toFixed(2);
  $('bar-extima').style.width = (viz.eight_criteria.extima * 100) + '%';
  $('val-calor').textContent = viz.eight_criteria.calor.toFixed(2);
  $('bar-calor').style.width = (viz.eight_criteria.calor * 100) + '%';
  $('val-repletio').textContent = viz.eight_criteria.repletio.toFixed(2);
  $('bar-repletio').style.width = (viz.eight_criteria.repletio * 100) + '%';

  // Hexagram
  $('hex-name').textContent = viz.hexagram;
  renderHexagram(data.pattern.bits);
  $('hex-interpretation').textContent = data.pattern.interpretation;

  // System state
  const badge = $('badge-bifurcation');
  badge.className = 'badge level-' + viz.bifurcation_level;
  badge.textContent = bifurcationLabel(viz.bifurcation_level);
  $('val-orthopathy').textContent = viz.orthopathy.toFixed(2);
  $('val-heteropathy').textContent = viz.heteropathy.toFixed(2);
  $('val-orbis').textContent = data.current_state.functional_complex?.matched_orbis || data.pattern.interpretation.split('Matched orbis: ')[1]?.split('.')[0] || '—';
  $('val-path').textContent = viz.path_length;

  // Treatment
  $('val-intensity').textContent = rec.intensity;
  const pts = $('points-list');
  pts.innerHTML = '';
  if (rec.conduits_points.length === 0) {
    pts.innerHTML = '<span style="font-size:0.75rem; color:var(--text-dim)">No points selected.</span>';
  } else {
    rec.conduits_points.forEach(p => {
      const tag = document.createElement('span');
      tag.className = 'point-tag';
      tag.textContent = p;
      pts.appendChild(tag);
    });
  }
  const adv = $('advice-list');
  adv.innerHTML = '';
  rec.lifestyle_advice.forEach(a => {
    const li = document.createElement('li');
    li.textContent = a;
    adv.appendChild(li);
  });

  // Path
  const tbody = $('path-body');
  tbody.innerHTML = '';
  data.current_state.diagnostic_path.forEach((entry, idx) => {
    const tr = document.createElement('tr');
    const time = entry.timestamp ? entry.timestamp.split('T')[1].split('.')[0] : '—';
    tr.innerHTML = `<td>${idx+1}</td><td>${time}</td><td>${entry.yang_dominant.toFixed(2)}</td><td>${entry.dominant_criteria.join(', ')}</td><td>${entry.matched_orbis}</td>`;
    tbody.appendChild(tr);
  });
}

async function runDiagnosis() {
  const payload = {
    subjective_warmth: parseFloat(inputs.warmth.scale(inputs.warmth.el.value)),
    skin_temp: parseFloat(inputs.temp.scale(inputs.temp.el.value)),
    pulse_rate: parseInt(inputs.pulse.scale(inputs.pulse.el.value)),
    voice_stress: parseFloat(inputs.stress.scale(inputs.stress.el.value)),
    posture_tension: parseFloat(inputs.tension.scale(inputs.tension.el.value)),
    mood: parseFloat(inputs.mood.scale(inputs.mood.el.value)),
    subjective_energy: parseFloat(inputs.energy.scale(inputs.energy.el.value)),
    sleep_quality: parseFloat(inputs.sleep.scale(inputs.sleep.el.value)),
    digestion: parseFloat(inputs.digestion.scale(inputs.digestion.el.value)),
  };
  const data = await post('/api/diagnose', payload);
  render(data);
}

async function resetHarness() {
  await post('/api/reset', {});
  location.reload();
}

async function sendObserverQuery() {
  const q = $('observer-query').value.trim();
  if (!q) return;
  const chat = $('observer-chat');
  chat.classList.remove('hidden');

  const entryUser = document.createElement('div');
  entryUser.className = 'chat-entry';
  entryUser.innerHTML = `<span class="role user">User</span> ${q}`;
  chat.appendChild(entryUser);

  // Build prompt (display only; in real use you'd send to LLM)
  const promptData = await post('/api/observer_prompt', { query: q });

  // Simulate observer response for now
  const state = await (await fetch('/api/state')).json();
  const pv = state.state.polarity_vector;
  let responseText = `Polarity reading: ${pv.yang > 0.55 ? 'yang-dominant (activity excess)' : pv.yin > 0.55 ? 'yin-dominant (structivity excess)' : 'balanced'}. `;
  if (q.toLowerCase().includes('warm') || q.toLowerCase().includes('hot')) {
    responseText += 'Calor indicator elevated. Consider splendor-yang complex. Suggest cooling yangsheng practices.';
  } else if (q.toLowerCase().includes('cold') || q.toLowerCase().includes('tired')) {
    responseText += 'Algor indicator noted. Consider reinforcing orthopathy via foot_shaoyin and hand_taiyin conduits.';
  } else {
    responseText += 'Further inquiry needed to localize orbis disruption.';
  }

  const entryObs = document.createElement('div');
  entryObs.className = 'chat-entry';
  entryObs.innerHTML = `<span class="role">Observer</span> ${responseText}`;
  chat.appendChild(entryObs);

  // Feed back into engine
  await post('/api/observer_response', { response: responseText });

  $('observer-query').value = '';
  chat.scrollTop = chat.scrollHeight;
}

// Load initial state
fetch('/api/state').then(r => r.json()).then(d => {
  if (d.state.diagnostic_path.length > 0) {
    // Re-render last state if present
    // Not stored server-side across resets, so skip for now
  }
});
