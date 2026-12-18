/**
 * Post Box: Friendly Landing Interactions
 * Handles subtle fade-in on scroll and auto-closing mobile navigation.
 */
(function () {
  "use strict";

  document.documentElement.classList.add("js-enabled");

  // 1. Subtle fade-in on scroll
  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealItems.length > 0) {
    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -24px 0px" }
    );
    revealItems.forEach((el) => observer.observe(el));
  } else {
    revealItems.forEach((el) => el.classList.add("is-visible"));
  }

  // 2. Auto-collapse mobile navbar on anchor navigation
  const navbarCollapse = document.getElementById("postboxNavbar");
  if (navbarCollapse && window.bootstrap) {
    navbarCollapse.querySelectorAll("a[href*='#']").forEach((link) => {
      link.addEventListener("click", () => {
        if (navbarCollapse.classList.contains("show")) {
          window.bootstrap.Collapse.getOrCreateInstance(navbarCollapse).hide();
        }
      });
    });
  }
})();
