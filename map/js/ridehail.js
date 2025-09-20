// ridehail.js
document.addEventListener("DOMContentLoaded", function() {
  var UA = window.UA || {};
  window.UA = UA;

  UA.Ridehail = {
    hail: function(start, end) {
      L.polyline([start, end], {color: "purple"}).addTo(UA.map);
      alert(`Ride hailed from [${start.lat.toFixed(4)}, ${start.lng.toFixed(4)}] to [${end.lat.toFixed(4)}, ${end.lng.toFixed(4)}]!`);
    }
  };
});
