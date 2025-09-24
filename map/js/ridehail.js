UA.ridehail = {
  points: [],
  showConfirmationPanel: function(start, end) {
    var old = document.getElementById("ridehail-panel");
    if (old) old.remove();

    var panel = document.createElement("div");
    panel.id = "ridehail-panel";
    panel.style.position = "absolute";
    panel.style.top = "150px";
    panel.style.right = "180px";
    panel.style.background = "white";
    panel.style.border = "1px solid #ccc";
    panel.style.borderRadius = "8px";
    panel.style.padding = "10px";
    panel.style.zIndex = 2000;
    panel.style.width = "220px";
    panel.style.boxShadow = "0 2px 6px rgba(0,0,0,0.2)";
    panel.innerHTML = `
      <div>
        <b>Ridehail Confirmation</b><br>
        From: [${start.lat.toFixed(4)}, ${start.lng.toFixed(4)}]<br>
        To: [${end.lat.toFixed(4)}, ${end.lng.toFixed(4)}]
      </div>
      <button id="confirm-ride-btn" style="width:100%;margin-top:6px;margin-bottom:4px;">Confirm Ride</button>
      <button id="cancel-ride-btn" style="width:100%;">Cancel</button>
    `;
    document.body.appendChild(panel);

    document.getElementById("confirm-ride-btn").onclick = function() {
      UA.ridehail.createRide(start, end);
      panel.remove();
      UA.Toolbox.mode = null;
      UA.ridehail.points = [];
    };
    document.getElementById("cancel-ride-btn").onclick = function() {
      panel.remove();
      UA.Toolbox.mode = null;
      UA.ridehail.points = [];
    };
  },
  createRide: function(start, end) {
    var line = L.polyline([start, end], { color: "purple", weight: 3 }).addTo(UA.map);
    line.on('mouseover', () => line.setStyle({ weight: 6 }));
    line.on('mouseout', () => line.setStyle({ weight: 3 }));
    line.on('click', () => UA.ridehail.showConfirmationPanel(start, end));
    alert("Ride successfully created!");
  }
};

UA.map.on('click', function(e) {
  if (UA.Toolbox.mode === "ridehail") {
    UA.ridehail.points.push(e.latlng);
    if (UA.ridehail.points.length === 2) {
      UA.ridehail.showConfirmationPanel(UA.ridehail.points[0], UA.ridehail.points[1]);
    }
  }
});
