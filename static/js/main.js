/**
 * Post Box: Minimal Client Interactions
 * Scroll reveal, mobile nav/drawer, password toggles, and form validation.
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
      { threshold: 0.12, rootMargin: "0px 0px -20px 0px" }
    );
    revealItems.forEach((el) => observer.observe(el));
  } else {
    revealItems.forEach((el) => el.classList.add("is-visible"));
  }

  // 2. Auto-collapse mobile public navbar on anchor navigation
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

  // 3. Dashboard mobile sidebar drawer
  const sidebar = document.getElementById("pbSidebar");
  const sidebarBackdrop = document.getElementById("pbSidebarBackdrop");
  const sidebarToggle = document.getElementById("pbSidebarToggle");

  if (sidebar && sidebarBackdrop && sidebarToggle) {
    const setDrawer = (open) => {
      sidebar.classList.toggle("is-open", open);
      sidebarBackdrop.classList.toggle("is-open", open);
      sidebarToggle.setAttribute("aria-expanded", open ? "true" : "false");
    };

    sidebarToggle.addEventListener("click", () => {
      setDrawer(!sidebar.classList.contains("is-open"));
    });

    sidebarBackdrop.addEventListener("click", () => setDrawer(false));

    sidebar.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        if (window.innerWidth < 768) {
          setDrawer(false);
        }
      });
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && sidebar.classList.contains("is-open")) {
        setDrawer(false);
      }
    });
  }

  // 4. Password visibility toggles on auth forms
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-toggle-password");
      const input = targetId ? document.getElementById(targetId) : null;
      const icon = btn.querySelector("i");
      if (!input) return;

      const isHidden = input.type === "password";
      input.type = isHidden ? "text" : "password";
      btn.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
      if (icon) {
        icon.classList.toggle("bi-eye", !isHidden);
        icon.classList.toggle("bi-eye-slash", isHidden);
      }
    });
  });

  // 5. Client-side confirm password match check on Register form
  const registerForm = document.getElementById("registerForm");
  const passwordInput = document.getElementById("password");
  const confirmInput = document.getElementById("confirm_password");
  const confirmError = document.getElementById("confirmPasswordClientError");

  if (registerForm && passwordInput && confirmInput) {
    const checkMatch = () => {
      if (!confirmInput.value) {
        confirmInput.classList.remove("is-invalid");
        if (confirmError) confirmError.textContent = "";
        return true;
      }
      const matches = passwordInput.value === confirmInput.value;
      confirmInput.classList.toggle("is-invalid", !matches);
      if (confirmError) {
        confirmError.textContent = matches ? "" : "Passwords do not match.";
      }
      return matches;
    };

    confirmInput.addEventListener("input", checkMatch);
    passwordInput.addEventListener("input", () => {
      if (confirmInput.value) checkMatch();
    });

    registerForm.addEventListener("submit", (event) => {
      if (!checkMatch()) {
        event.preventDefault();
        confirmInput.focus();
      }
    });
  }

  // 6. Settings provider preset buttons (active providers only)
  const presetBtns = document.querySelectorAll(".pb-preset-btn:not([disabled])");
  const providerInput = document.getElementById("providerInput");
  const hostInput = document.getElementById("smtp_host");
  const portInput = document.getElementById("smtp_port");

  if (presetBtns.length > 0 && hostInput && portInput) {
    presetBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        presetBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");

        const provider = btn.dataset.provider || "gmail";
        const host = btn.dataset.host;
        const port = btn.dataset.port;

        if (providerInput) providerInput.value = provider;
        if (host) hostInput.value = host;
        if (port) portInput.value = port;
      });
    });
  }
})();
