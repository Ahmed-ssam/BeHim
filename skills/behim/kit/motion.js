/* BeHim kit: motion.js. The menu button, and the statement's highlighter moment.
   Everything here is finite and honours prefers-reduced-motion; the page reads fully without it. */
(function () {
  var root = document.documentElement;
  root.classList.add("js");

  var nav = document.querySelector(".nav");
  var toggle = document.querySelector(".nav__toggle");
  if (nav && toggle) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.querySelectorAll(".nav__links a").forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Artwork marked data-reveal assembles once, when it first comes into view.
  var reveals = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
  if (reveals.length) {
    if (!("IntersectionObserver" in window)) {
      reveals.forEach(function (r) { r.classList.add("in"); });
    } else {
      var ro = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); }
        });
      }, { rootMargin: "0px 0px -15% 0px" });
      reveals.forEach(function (r) { ro.observe(r); });
    }
  }

  var marks = Array.prototype.slice.call(document.querySelectorAll(".statement mark"));
  if (!marks.length) return;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !("IntersectionObserver" in window)) {
    marks.forEach(function (m) { m.classList.add("on"); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); }
    });
  }, { rootMargin: "0px 0px -30% 0px" });
  marks.forEach(function (m, i) { m.style.transitionDelay = i * 140 + "ms"; io.observe(m); });
})();
