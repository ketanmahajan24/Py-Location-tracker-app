const btn = document.getElementById('btn');
const output = document.getElementById('output');

btn.addEventListener('click', () => {
  if (!navigator.geolocation) {
    output.textContent = 'Geolocation not supported.';
    return;
  }

  navigator.geolocation.getCurrentPosition(async (pos) => {
    const payload = {
      latitude: pos.coords.latitude,
      longitude: pos.coords.longitude,
      accuracy: pos.coords.accuracy,
      timestamp: new Date(pos.timestamp).toISOString()
    };

    output.textContent = 'Sending location...\n' + JSON.stringify(payload, null, 2);

    const res = await fetch('/save_location', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const j = await res.json();
    output.textContent += '\n\nServer response:\n' + JSON.stringify(j, null, 2);

  }, err => {
    output.textContent = 'Error: ' + err.message;
  });
});
