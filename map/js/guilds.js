var UA = window.UA || {};
window.UA = UA;

UA.Toolbox = UA.Toolbox || {
  mode: null
};




var Guilds = (function(){
  var guildTypes = {
    "Garden Guild": "green",
    "Tech Guild": "blue",
    "Adventure Guild": "orange",
    "Mystery Guild": "purple",
    "Healing Guild": "red",
    "Art Guild": "pink",
    "Knowledge Guild": "darkblue",
    "Trade Guild": "brown"
  };

  var guilds = {};
  var guildId = 1;

  function makeMarker(lat, lon, color) {
    return L.circleMarker([lat, lon], {
      radius: 8,
      fillColor: color,
      color: "#000",
      weight: 1,
      opacity: 1,
      fillOpacity: 0.8
    });
  }

  function addGuild(latlng) {
    var lat = latlng.lat.toFixed(5);
    var lon = latlng.lng.toFixed(5);

    var form = document.createElement("div");

    var label = document.createElement("label");
    label.innerText = "Guild Type: ";
    form.appendChild(label);

    var select = document.createElement("select");
    for (var type in guildTypes) {
      var option = document.createElement("option");
      option.value = type;
      option.innerText = type;
      select.appendChild(option);
    }
    form.appendChild(select);

    var btn = document.createElement("button");
    btn.innerText = "Create Guild";
    btn.onclick = function() {
      var guildType = select.value;
      var id = guildId++;
      var name = guildType + " #" + id;

      var marker = makeMarker(lat, lon, guildTypes[guildType]).addTo(UA.map);
      marker.bindPopup(`
        <b>${name}</b><br>
        Type: ${guildType}<br>
        <button onclick="Guilds.addGatewayPrompt(${id})">Add Gateway</button>
        <button onclick="Guilds.deleteGuild(${id})">Delete Guild</button>
      `);

      guilds[id] = {id, name, type: guildType, lat, lon, marker};
      UA.map.closePopup();
    };
    form.appendChild(btn);

    L.popup().setLatLng(latlng).setContent(form).openOn(UA.map);
  }

  function addGatewayPrompt(id) {
    alert("Gateway added to " + guilds[id].name + "! (stub)");
  }

  function deleteGuild(id) {
    if (guilds[id]) {
      UA.map.removeLayer(guilds[id].marker);
      delete guilds[id];
    }
  }

  // Map click → guild creation
  UA.map.on('click', function(e) {
    if (Toolbox.currentMode === null) { // only if not in node/ridehail mode
      addGuild(e.latlng);
    }
  });

  return { addGatewayPrompt, deleteGuild, guildTypes };
})();
