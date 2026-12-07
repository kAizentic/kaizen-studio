// Brand guide interactivity — vanilla JS, no dependencies, works offline.
document.addEventListener("click", function (e) {
  var copy = e.target.closest("[data-copy]");
  if (copy) {
    var value = copy.getAttribute("data-copy");
    navigator.clipboard.writeText(value).then(function () {
      copy.classList.add("copied");
      setTimeout(function () {
        copy.classList.remove("copied");
      }, 1200);
    });
    return;
  }

  // Click-to-reveal: toggle the hidden snippet a trigger points at.
  var reveal = e.target.closest("[data-reveal]");
  if (reveal) {
    var target = document.getElementById(reveal.getAttribute("data-reveal"));
    if (target) {
      var open = target.hasAttribute("hidden");
      if (open) target.removeAttribute("hidden");
      else target.setAttribute("hidden", "");
      reveal.classList.toggle("open", open);
    }
  }
});
