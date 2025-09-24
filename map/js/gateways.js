var UA = window.UA || {};
window.UA = UA;

UA.gateways = UA.gateways || {};

UA.gateways.init = function() {
  if (!UA.map) return;

  UA.map.on('click', function(e) {
    if (UA.Toolbox.mode === "gateway") {
      UA.gateways.showPanel(e.latlng);
    }
  });
};

UA.gateways.showPanel = function(latlng) {
  var old = document.getElementById("gateway-panel");
  if (old) old.remove();

  var panel = document.createElement("div");
  panel.id = "gateway-panel";
  panel.style = `
    position:absolute; top:150px; right:180px;
    background:white; padding:10px; border:1px solid #ccc;
    border-radius:8px; z-index:2000; width:220px;
  `;
  panel.innerHTML = `
    <div><b>Place Gateway</b></div><br>
    <label>Name: <input type="text" id="gateway-name" placeholder="Gateway name"></label><br><br>
    <button id="confirm-gateway-btn">Place Gateway</button>
    <button id="cancel-gateway-btn">Cancel</button>
  `;
  document.body.appendChild(panel);

  document.getElementById("confirm-gateway-btn").onclick = function() {
    alert("Gateway placed at: " + latlng.lat.toFixed(4) + ", " + latlng.lng.toFixed(4));
    panel.remove();
    UA.Toolbox.mode = null;
  };
  document.getElementById("cancel-gateway-btn").onclick = function() {
    panel.remove();
    UA.Toolbox.mode = null;
  };
};

document.addEventListener("DOMContentLoaded", function() {
  if (UA.map && UA.gateways.init) UA.gateways.init();
});
