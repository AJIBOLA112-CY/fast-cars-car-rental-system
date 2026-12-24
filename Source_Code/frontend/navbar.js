/*
 * navbar.js — shared navigation behaviour for every FAST CARS page.
 *
 *   • Detects whether the visitor is logged in (via /api/accounts/me/).
 *   • Logged in  → desktop button becomes "Dashboard", a "Logout" button
 *                  appears next to it; mobile menu gets the same links.
 *   • Logged out → desktop button stays "Login" and a "Sign Up" button is
 *                  inserted next to it; mobile menu gets a "Sign Up" link.
 *
 *   • The "Home" link only navigates — it never logs anyone out.
 *
 * Include this script on every page that has a navbar, right before </body>.
 */
(function () {
  "use strict";

  var API = "http://127.0.0.1:8001";

  /* -- helpers ---------------------------------------------------------- */

  async function getCsrf() {
    var r = await fetch(API + "/api/accounts/csrf/", { credentials: "include" });
    var d = await r.json();
    return d.csrfToken;
  }

  async function isLoggedIn() {
    try {
      var r = await fetch(API + "/api/accounts/me/", { credentials: "include" });
      if (!r.ok) return null;
      return await r.json();
    } catch (e) {
      return null;
    }
  }

  function logout() {
    return getCsrf().then(function (token) {
      return fetch(API + "/api/accounts/logout/", {
        method: "POST",
        credentials: "include",
        headers: { "X-CSRFToken": token },
      });
    });
  }

  /* Build a small link styled like the existing login button */
  function makeNavButton(text, href, extraClass) {
    var a = document.createElement("a");
    a.className = "login-btn" + (extraClass ? " " + extraClass : "");
    a.textContent = text;
    a.href = href;
    return a;
  }

  /* -- main ------------------------------------------------------------- */

  document.addEventListener("DOMContentLoaded", function () {
    var navbar = document.querySelector("header.navbar");

    /* If the page manages its own navbar (e.g. dashboard), skip entirely. */
    if (navbar && navbar.dataset.navbarManaged === "true") return;

    var desktopBtn = document.querySelector("header.navbar .login-btn");
    var mobileNav = document.getElementById("mobileNav");

    /* The car-details page has its own handler for #carDetailsLogin; we still
       want to add logout/signup next to it, but let its own script manage the
       button text/href. */
    var isCarDetails = desktopBtn && desktopBtn.id === "carDetailsLogin";

    isLoggedIn().then(function (user) {
      if (user) {
        /* ---- Logged IN ---- */
        if (desktopBtn && !isCarDetails) {
          desktopBtn.textContent = "Dashboard";
          desktopBtn.href = "dashboard.html";
          desktopBtn.removeAttribute("onclick");
        }

        /* Add a logout button next to the desktop button — but only if the
           page does not already have one (the dashboard already has
           #logoutButton in its nav). */
        var hasDesktopLogout =
          document.querySelector(".navbar .nav-logout-btn") ||
          document.querySelector(".navbar #logoutButton");
        if (desktopBtn && !hasDesktopLogout) {
          var logoutBtn = makeNavButton("Logout", "#", "nav-logout-btn");
          logoutBtn.style.marginLeft = "10px";
          logoutBtn.addEventListener("click", function (e) {
            e.preventDefault();
            logoutBtn.textContent = "…";
            logout().finally(function () {
              localStorage.removeItem("fastCarsLoggedIn");
              localStorage.removeItem("fastCarsCurrentUser");
              window.location.href = "login.html";
            });
          });
          desktopBtn.parentNode.insertBefore(logoutBtn, desktopBtn.nextSibling);
        }

        /* Mobile menu: add Dashboard + Logout links for logged-in users. */
        if (mobileNav) {
          var mLogin = mobileNav.querySelector(".mobile-login-link");
          if (mLogin) {
            mLogin.textContent = "Dashboard";
            mLogin.href = "dashboard.html";
            mLogin.classList.remove("mobile-login-link");
          } else if (!mobileNav.querySelector('a[href="dashboard.html"]')) {
            var mDash = document.createElement("a");
            mDash.href = "dashboard.html";
            mDash.textContent = "Dashboard";
            mobileNav.appendChild(mDash);
          }
          var hasMobileLogout =
            mobileNav.querySelector(".mobile-logout-link") ||
            mobileNav.querySelector("#logoutButton");
          if (!hasMobileLogout) {
            var mLogout = document.createElement("a");
            mLogout.href = "#";
            mLogout.className = "mobile-logout-link";
            mLogout.textContent = "Logout";
            mLogout.addEventListener("click", function (e) {
              e.preventDefault();
              logout().finally(function () {
                localStorage.removeItem("fastCarsLoggedIn");
                localStorage.removeItem("fastCarsCurrentUser");
                window.location.href = "login.html";
              });
            });
            mobileNav.appendChild(mLogout);
          }
        }
      } else {
        /* ---- Logged OUT ---- */
        /* Desktop: add a "Sign Up" button next to Login (avoid duplicates). */
        if (desktopBtn && !document.querySelector(".navbar .nav-signup-btn")) {
          var signupBtn = makeNavButton("Sign Up", "register.html", "nav-signup-btn");
          signupBtn.style.marginLeft = "10px";
          desktopBtn.parentNode.insertBefore(signupBtn, desktopBtn.nextSibling);
        }

        /* Mobile menu: add a "Sign Up" link after Login. */
        if (mobileNav) {
          var mLogin2 = mobileNav.querySelector(".mobile-login-link");
          if (mLogin2 && !mobileNav.querySelector(".mobile-signup-link")) {
            var mSignup = document.createElement("a");
            mSignup.href = "register.html";
            mSignup.className = "mobile-signup-link";
            mSignup.textContent = "Sign Up";
            mLogin2.parentNode.insertBefore(mSignup, mLogin2.nextSibling);
          }
        }
      }
    });
  });
})();
