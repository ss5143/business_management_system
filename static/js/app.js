/* Business Management System — UI effects (3D tilt, menu, toasts, PWA) */
(function () {
    "use strict";

    var reduceMotion = window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var canHover = window.matchMedia &&
        window.matchMedia("(hover: hover) and (pointer: fine)").matches;

    /* ---------- Mobile menu ---------- */
    function setupMenu() {
        var toggle = document.getElementById("menuToggle");
        var backdrop = document.getElementById("sidebarBackdrop");
        if (toggle) {
            toggle.addEventListener("click", function () {
                document.body.classList.toggle("nav-open");
            });
        }
        if (backdrop) {
            backdrop.addEventListener("click", function () {
                document.body.classList.remove("nav-open");
            });
        }
        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape") {
                document.body.classList.remove("nav-open");
            }
        });
    }

    /* ---------- Active sidebar link ---------- */
    function setupActiveLink() {
        var path = window.location.pathname;
        var best = null;
        var bestLen = -1;
        document.querySelectorAll(".sidebar .menu-link[data-match]").forEach(function (link) {
            link.getAttribute("data-match").split(" ").forEach(function (prefix) {
                var hit = prefix === "/" ? path === "/" : path.indexOf(prefix) === 0;
                if (hit && prefix.length > bestLen) {
                    best = link;
                    bestLen = prefix.length;
                }
            });
        });
        if (best) {
            best.classList.add("active");
        }
    }

    /* ---------- 3D tilt on cards ---------- */
    function setupTilt() {
        if (reduceMotion || !canHover) {
            return;
        }
        document.querySelectorAll(".tilt").forEach(function (el) {
            var max = parseFloat(el.getAttribute("data-tilt") || "8");
            var frame = null;

            el.addEventListener("mousemove", function (e) {
                var rect = el.getBoundingClientRect();
                var x = (e.clientX - rect.left) / rect.width - 0.5;
                var y = (e.clientY - rect.top) / rect.height - 0.5;
                if (frame) {
                    cancelAnimationFrame(frame);
                }
                frame = requestAnimationFrame(function () {
                    el.style.transition = "transform .08s linear";
                    el.style.transform =
                        "perspective(900px) rotateX(" + (-y * max).toFixed(2) + "deg) " +
                        "rotateY(" + (x * max).toFixed(2) + "deg) translateY(-4px)";
                });
            });

            el.addEventListener("mouseleave", function () {
                if (frame) {
                    cancelAnimationFrame(frame);
                }
                el.style.transition = "transform .6s cubic-bezier(.2,.8,.2,1)";
                el.style.transform = "";
            });
        });
    }

    /* ---------- Staggered entrance ---------- */
    function setupReveal() {
        var items = document.querySelectorAll(".reveal");
        items.forEach(function (el, i) {
            el.style.animationDelay = Math.min(i * 60, 600) + "ms";
        });
    }

    /* ---------- Count-up numbers ---------- */
    function setupCountUp() {
        if (reduceMotion) {
            return;
        }
        document.querySelectorAll("[data-count]").forEach(function (el) {
            var raw = el.getAttribute("data-count");
            var target = parseFloat(raw);
            if (!isFinite(target)) {
                return;
            }
            var decimals = (raw.split(".")[1] || "").length;
            var prefix = el.getAttribute("data-prefix") || "";
            var start = null;
            var duration = 900;

            function fmt(n) {
                return prefix + n.toLocaleString("en-US", {
                    minimumFractionDigits: decimals,
                    maximumFractionDigits: decimals
                });
            }

            function step(ts) {
                if (!start) {
                    start = ts;
                }
                var p = Math.min((ts - start) / duration, 1);
                var eased = 1 - Math.pow(1 - p, 3);
                el.textContent = fmt(target * eased);
                if (p < 1) {
                    requestAnimationFrame(step);
                }
            }
            requestAnimationFrame(step);
        });
    }

    /* ---------- Toast messages ---------- */
    function setupToasts() {
        document.querySelectorAll(".toast-3d").forEach(function (toast, i) {
            var close = function () {
                toast.classList.add("hide");
                setTimeout(function () {
                    toast.remove();
                }, 420);
            };
            var btn = toast.querySelector(".close");
            if (btn) {
                btn.addEventListener("click", close);
            }
            var isError = toast.classList.contains("error");
            setTimeout(close, (isError ? 9000 : 5000) + i * 400);
        });
    }

    /* ---------- Quick table search ---------- */
    function setupTableFilter() {
        document.querySelectorAll("[data-table-filter]").forEach(function (input) {
            var table = document.getElementById(input.getAttribute("data-table-filter"));
            if (!table) {
                return;
            }
            input.addEventListener("input", function () {
                var q = input.value.trim().toLowerCase();
                table.querySelectorAll("tbody tr").forEach(function (row) {
                    if (row.querySelector(".empty-state")) {
                        return;
                    }
                    row.style.display = row.textContent.toLowerCase().indexOf(q) === -1 ? "none" : "";
                });
            });
        });
    }

    /* ---------- PWA install ---------- */
    function setupPwa() {
        if ("serviceWorker" in navigator) {
            window.addEventListener("load", function () {
                navigator.serviceWorker.register("/service-worker.js").catch(function () {});
            });
        }

        var installPrompt = null;
        var installButton = document.getElementById("installAppBtn");

        window.addEventListener("beforeinstallprompt", function (event) {
            event.preventDefault();
            installPrompt = event;
        });

        if (installButton) {
            installButton.addEventListener("click", function () {
                if (installPrompt) {
                    installPrompt.prompt();
                    installPrompt.userChoice.finally(function () {
                        installPrompt = null;
                    });
                } else {
                    alert(
                        "Install ke liye Chrome/Edge menu ke three dots par click karein " +
                        "aur Install App select karein. Agar option nahi hai to page " +
                        "refresh karke dobara check karein."
                    );
                }
            });
        }
    }

    document.addEventListener("DOMContentLoaded", function () {
        setupMenu();
        setupActiveLink();
        setupReveal();
        setupTilt();
        setupCountUp();
        setupToasts();
        setupTableFilter();
        setupPwa();
    });
})();
