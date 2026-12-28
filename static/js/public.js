/* Public pages: mobile menu, reading progress, table of contents */
(function () {
    "use strict";

    document.addEventListener("DOMContentLoaded", function () {

        /* Mobile menu */
        var burger = document.getElementById("navBurger");
        var links = document.getElementById("siteLinks");
        if (burger && links) {
            burger.addEventListener("click", function () {
                var open = links.classList.toggle("open");
                burger.setAttribute("aria-expanded", open ? "true" : "false");
            });
            links.querySelectorAll("a").forEach(function (a) {
                a.addEventListener("click", function () {
                    links.classList.remove("open");
                });
            });
        }

        /* Current page in the menu */
        document.querySelectorAll("[data-nav]").forEach(function (a) {
            if (window.location.pathname.indexOf(a.getAttribute("data-nav")) === 0) {
                a.classList.add("active");
            }
        });

        /* Reading progress (only on long pages) */
        var bar = document.getElementById("readProgress");
        if (bar) {
            var update = function () {
                var max = document.documentElement.scrollHeight - window.innerHeight;
                bar.style.width = max > 0 ? Math.min(100, (window.scrollY / max) * 100) + "%" : "0";
            };
            window.addEventListener("scroll", update, { passive: true });
            update();
        }

        /* Table of contents from the article's h2 headings */
        var toc = document.getElementById("tocList");
        var prose = document.querySelector(".prose");
        if (toc && prose) {
            var heads = prose.querySelectorAll("h2");
            heads.forEach(function (h, i) {
                if (h.closest(".related")) {
                    return;
                }
                if (!h.id) {
                    h.id = "section-" + (i + 1);
                }
                var li = document.createElement("li");
                var a = document.createElement("a");
                a.href = "#" + h.id;
                a.innerHTML = '<i class="bi bi-dot"></i>';
                a.appendChild(document.createTextNode(h.textContent.trim()));
                li.appendChild(a);
                toc.appendChild(li);
            });
            if (!toc.children.length) {
                var card = toc.closest(".side-card");
                if (card) {
                    card.remove();
                }
            }
        }
    });
})();
