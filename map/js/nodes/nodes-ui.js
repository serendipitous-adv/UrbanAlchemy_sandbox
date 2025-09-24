var UA = window.UA || {};
window.UA = UA;

UA.nodes = UA.nodes || {};
UA.nodes.list = UA.nodes.list || {};

UA.guildTypes = {
  "Garden Guild": "green",
  "Tech Guild": "blue",
  "Adventure Guild": "orange",
  "Mystery Guild": "purple",
  "Healing Guild": "red",
  "Art Guild": "pink",
  "Knowledge Guild": "darkblue",
  "Trade Guild": "brown"
};

UA.nodes.init = function() {
  if (!UA.map) {
    console.error("UA.map not defined!");
    return;
  }

  // Map click handler for node placement
  UA.map.on('click', function(e) {
    if (UA.Toolbox.mode === "activate") {
      UA.nodes.showPlacementPanel(e.latlng);
    }
  });
};

UA.nodes.showPlacementPanel = function(latlng, existingNode) {
  // Remove any existing panel
  var old = document.getElementById("node-panel");
  if (old) old.remove();

  var panel = document.createElement("div");
  panel.id = "node-panel";
  panel.style = `
    position:absolute; top:150px; right:180px;
    background:white; padding:10px; border:1px solid #ccc;
    border-radius:8px; z-index:2000; width:220px;
  `;

  var nodeName = existingNode ? existingNode.options.nodeName : "";
  var nodeType = existingNode ? existingNode.options.nodeType : "";

  var typeOptions = `<option value="">(none)</option>`;
  for (var t in UA.guildTypes) {
    typeOptions += `<option value="${t}" ${t === nodeType ? "selected" : ""}>${t}</option>`;
  }

  panel.innerHTML = `
    <div><b>${existingNode ? "Edit Node" : "Place Node"}</b></div><br>
    <label>Name: <input type="text" id="node-name" placeholder="Node name" value="${nodeName}"></label><br><br>
    <label>Type: <select id="node-type">${typeOptions}</select></label><br><br>
    <button id="confirm-node-btn">${existingNode ? "Update Node" : "Place Node"}</button>
    ${existingNode ? '<button id="delete-node-btn">Delete Node</button>' : ''}
    <button id="cancel-node-btn">Cancel</button>
  `;
  document.body.appendChild(panel);

  // Confirm
  document.getElementById("confirm-node-btn").onclick = function() {
    var name = document.getElementById("node-name").value || "Unnamed Node";
    var type = document.getElementById("node-type").value || "";

    if (existingNode) {
      existingNode.setStyle({ fillColor: type ? UA.guildTypes[type] : "gray" });
      existingNode.bindPopup(UA.nodes.generatePopupContent(existingNode, name, type));
      existingNode.options.nodeName = name;
      existingNode.options.nodeType = type;
    } else {
      var circle = L.circleMarker(latlng, {
        radius: 10,
        fillColor: type ? UA.guildTypes[type] : "gray",
        color: "#000",
        weight: 1,
        fillOpacity: 0.8,
        nodeName: name,
        nodeType: type
      }).addTo(UA.map);

      circle.bindPopup(UA.nodes.generatePopupContent(circle, name, type));

      circle.on('click', function(e) {
        UA.nodes.showPlacementPanel(e.latlng, circle);
      });

      UA.nodes.list[circle._leaflet_id] = circle;
    }

    panel.remove();
    UA.Toolbox.mode = null;
  };

  // Delete
  if (existingNode) {
    document.getElementById("delete-node-btn").onclick = function() {
      UA.map.removeLayer(existingNode);
      delete UA.nodes.list[existingNode._leaflet_id];
      panel.remove();
      UA.Toolbox.mode = null;
    };
  }

  // Cancel
  document.getElementById("cancel-node-btn").onclick = function() {
    panel.remove();
    UA.Toolbox.mode = null;
  };
};

UA.nodes.generatePopupContent = function(marker, name, type) {
  return `<b>${name}</b><br>Type: ${type || "(none)"}<br>
    <button onclick="UA.nodes.showPlacementPanel(L.latLng(${marker.getLatLng().lat}, ${marker.getLatLng().lng}), UA.nodes.list[${marker._leaflet_id}])">Edit</button>`;
};

// Initialize nodes after DOM + map are ready
document.addEventListener("DOMContentLoaded", function() {
  if (UA.map && UA.nodes.init) UA.nodes.init();
});
