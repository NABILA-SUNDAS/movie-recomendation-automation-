// =======================
//  SIMPLE FRONT-END DATA
// =======================

const MOVIES = [
  {
    id: "extraction",
    title: "Extraction",
    type: "movie",
    year: 2020,
    tag: "Action",
    image: "a1.png",
  },
  {
    id: "red-notice",
    title: "Red Notice",
    type: "movie",
    year: 2021,
    tag: "Action · Comedy",
    image: "a2.png",
  },
  {
    id: "bird-box",
    title: "Bird Box",
    type: "movie",
    year: 2018,
    tag: "Thriller",
    image: "a3.png",
  },
  {
    id: "the-gray-man",
    title: "The Gray Man",
    type: "movie",
    year: 2022,
    tag: "Spy · Action",
    image: "a4.png",
  },
  {
    id: "6-underground",
    title: "6 Underground",
    type: "movie",
    year: 2019,
    tag: "Action",
    image: "a5.png",
  },
  {
    id: "enola-holmes",
    title: "Enola Holmes",
    type: "movie",
    year: 2020,
    tag: "Mystery",
    image: "a6.png",
  },
  // ---- SERIES ----
  {
    id: "money-heist",
    title: "Money Heist",
    type: "series",
    year: 2017,
    tag: "Crime Series",
    image: "a7.png",     // make sure this file exists
  },
  {
    id: "stranger-things",
    title: "Stranger Things",
    type: "series",
    year: 2016,
    tag: "Sci-Fi Series",
    image: "a8.png",     // make sure this file exists
  },
  {
    id: "the-witcher",
    title: "The Witcher",
    type: "series",
    year: 2019,
    tag: "Fantasy Series",
    image: "a9.png",     // make sure this file exists
  },
  {
    id: "squid-game",
    title: "Squid Game",
    type: "series",
    year: 2021,
    tag: "Thriller Series",
    image: "a10.png",    // make sure this file exists
  },
  {
    id: "queen-gambit",
    title: "The Queen's Gambit",
    type: "series",
    year: 2020,
    tag: "Drama Series",
    image: "a11.png",    // make sure this file exists
  },
  // ---- EXTRA MOVIES FOR MY LIST ETC. ----
  {
    id: "dont-look-up",
    title: "Don't Look Up",
    type: "movie",
    year: 2021,
    tag: "Comedy · Drama",
    image: "a12.png",
  },
  {
    id: "army-of-the-dead",
    title: "Army of the Dead",
    type: "movie",
    year: 2021,
    tag: "Zombie · Action",
    image: "a13.png",
  },
];

// =======================
//  LOCAL STORAGE HELPERS
// =======================

const STORAGE_KEY = "movieflix_my_list_v1";

function getMyList() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveMyList(list) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
}

function toggleMyList(id) {
  const now = getMyList();
  const index = now.indexOf(id);
  if (index === -1) {
    now.push(id);
  } else {
    now.splice(index, 1);
  }
  saveMyList(now);
}

function isInMyList(id) {
  return getMyList().includes(id);
}

// =======================
//  GENERIC HELPERS
// =======================

// Filter by search text + type (movie / series / all)
function filterItems(query, type) {
  const q = query.trim().toLowerCase();
  return MOVIES.filter((item) => {
    if (type && item.type !== type) return false;
    if (!q) return true;
    return item.title.toLowerCase().includes(q);
  });
}

// Render card grid into any container
function renderCards(containerId, items) {
  const container = document.getElementById(containerId);
  if (!container) return;

  if (!items || !items.length) {
    container.innerHTML =
      '<p class="section-subtitle">No titles found.</p>';
    return;
  }

  const myList = getMyList();

  container.innerHTML = items
    .map((item) => {
      const inList = myList.includes(item.id);
      const typeLabel = item.type === "movie" ? "Movie" : "Series";

      return `
        <article class="card">
          <div class="card-img">
            <img src="${item.image}" alt="${item.title}" />
          </div>
          <div class="card-body">
            <div class="card-title">${item.title}</div>
            <div class="card-meta">
              <span>${item.year}</span>
              <span class="card-tag">${item.tag}</span>
            </div>
            <div class="card-actions">
              <button class="primary add-to-list" data-id="${item.id}">
                ${inList ? "IN MY LIST ✓" : "ADD TO MY LIST"}
              </button>
              <button class="secondary" disabled>${typeLabel}</button>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

// =======================
//  HOME PAGE LOGIC
// =======================

function initHomePage() {
  const recommendedRow = document.getElementById("recommendedRow");
  const homeForm = document.getElementById("homeSearchForm");
  const searchInput = document.getElementById("searchInput");
  const info = document.getElementById("searchResultInfo");
  const surpriseBtn = document.getElementById("surpriseBtn");

  // Recommended row – first 6 items
  if (recommendedRow) {
    const firstSix = MOVIES.slice(0, 6);
    renderCards("recommendedRow", firstSix);
  }

  // Search on hero
  if (homeForm && searchInput && info) {
    homeForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const q = searchInput.value.trim();
      if (!q) {
        info.textContent =
          "Type a movie name to get smart suggestions.";
        return;
      }
      const matches = filterItems(q);
      if (!matches.length) {
        info.textContent = `No exact match for “${q}”. Try a different title or check the Movies page.`;
      } else {
        const names = matches.map((m) => m.title).join(", ");
        info.textContent = `We found: ${names}. You can add them to My List from the Movies or Series pages.`;
      }
    });
  }

  // Surprise me – random title
  if (surpriseBtn && info) {
    surpriseBtn.addEventListener("click", () => {
      const random =
        MOVIES[Math.floor(Math.random() * MOVIES.length)];
      info.textContent = `Tonight we recommend: ${random.title} (${random.year}) – ${random.tag}.`;
    });
  }
}

// =======================
//  MOVIES PAGE LOGIC
// =======================

function initMoviesPage() {
  const grid = document.getElementById("moviesGrid");
  const form = document.getElementById("moviesSearchForm");
  const input = document.getElementById("moviesSearchInput");
  if (!grid) return; // not on this page

  function updateMovies() {
    const q = input ? input.value : "";
    const results = filterItems(q, "movie");
    renderCards("moviesGrid", results);
  }

  updateMovies();

  if (form && input) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      updateMovies();
    });

    input.addEventListener("input", updateMovies);
  }
}

// =======================
//  SERIES PAGE LOGIC
// =======================

function initSeriesPage() {
  const grid = document.getElementById("seriesGrid");
  const form = document.getElementById("seriesSearchForm");
  const input = document.getElementById("seriesSearchInput");
  if (!grid) return; // not on this page

  function updateSeries() {
    const q = input ? input.value : "";
    const results = filterItems(q, "series");
    renderCards("seriesGrid", results);
  }

  updateSeries();

  if (form && input) {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      updateSeries();
    });

    input.addEventListener("input", updateSeries);
  }
}

// =======================
//  MY LIST PAGE LOGIC
// =======================

function initMyListPage() {
  const grid = document.getElementById("myListGrid");
  if (!grid) return; // not on this page

  function updateMyList() {
    const ids = getMyList();
    const items = MOVIES.filter((m) => ids.includes(m.id));
    renderCards("myListGrid", items);
  }

  updateMyList();

  // If localStorage changes in another tab (optional)
  window.addEventListener("storage", (e) => {
    if (e.key === STORAGE_KEY) updateMyList();
  });
}

// =======================
//  GLOBAL: ADD TO MY LIST
// =======================

document.addEventListener("click", (e) => {
  const btn = e.target.closest(".add-to-list");
  if (!btn) return;

  const id = btn.getAttribute("data-id");
  if (!id) return;

  toggleMyList(id);

  // Re-render every grid that exists on current page
  const idsToRefresh = [
    "recommendedRow",
    "moviesGrid",
    "seriesGrid",
    "myListGrid",
  ];

  idsToRefresh.forEach((containerId) => {
    const el = document.getElementById(containerId);
    if (!el) return;

    if (containerId === "recommendedRow") {
      renderCards("recommendedRow", MOVIES.slice(0, 6));
    } else if (containerId === "moviesGrid") {
      const input = document.getElementById("moviesSearchInput");
      const q = input ? input.value : "";
      renderCards("moviesGrid", filterItems(q, "movie"));
    } else if (containerId === "seriesGrid") {
      const input = document.getElementById("seriesSearchInput");
      const q = input ? input.value : "";
      renderCards("seriesGrid", filterItems(q, "series"));
    } else if (containerId === "myListGrid") {
      const ids = getMyList();
      const items = MOVIES.filter((m) => ids.includes(m.id));
      renderCards("myListGrid", items);
    }
  });
});

// =======================
//  INITIALISE PAGES
// =======================

document.addEventListener("DOMContentLoaded", () => {
  initHomePage();
  initMoviesPage();
  initSeriesPage();
  initMyListPage();
});
