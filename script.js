/* =====================================================================
   Kelvin Kung — Portfolio Application Logic (script.js)
   Features: Multi-language Support, Dynamic Views, Globe 3D Data,
             Lazy Loading, Encapsulated Module Pattern
   ===================================================================== */

const PortfolioApp = (() => {
  "use strict";
  const I18N = {
    en: {
      "name": "Kelvin Kung",
      "nav-about": "About",
      "nav-exp": "Experience",
      "nav-projects": "Projects",
      "nav-contact": "Contact",
      "about-title": "Kelvin Kung",
      "about-intro": "Kelvin Kung is an Electrical and Electronics Engineer currently pursuing a Master's degree at Kyushu Institute of Technology (KYUTECH), researching Very Large Scale Integration (VLSI) testing methodologies.",
      "about-body": "Kelvin worked at the Technological University of Panama (UTP) from 2022 to 2025, leading high-voltage electrical systems design with an emphasis on real-world innovation. Throughout his career, he designed and installed complex electrical infrastructure — lightning protection, grounding systems, and reactive power compensation — and established national benchmarks for university electricity monitoring using SCADA and Power BI.",
      "about-body1": "He conducted and organized power quality analysis campaigns across public and private sectors nationwide, and has hands-on expertise in 13.8 kV distribution systems, ensuring safety, efficiency, and regulatory compliance.",
      "about-body2": "On the electronics side, his work spans electromechanical teleoperation, hyperspectral analysis for precision agriculture, and co-authoring Panama's first patented nanoelectrical semiconductor circuit. He has contributed to IEEE conferences and Neurocomputing (Elsevier) publications and designed a stadium scoreboard for UTP's baseball field.",
      "about-body3": "In 2023 and 2024, Kelvin served as international judge for RoboCup Jr. competitions in Europe and the Americas. He has built low-cost robotics kits deployed in public schools and led assistive technology projects, including a smart wheelchair system for paraplegic individuals.",
      "about-conclusion": "B.S. in Electrical and Electronics Engineering — Technological University of Panama (2022).",
      "exp-title": "Experience",
      "exp-academic": "Academic",
      "exp-research": "Research",
      "exp-professional": "Professional",
      "exp-academic-summary": "Degrees, teaching, and academic achievements in Electrical and Electronics Engineering — fostering innovation through education and mentorship.",
      "exp-research-summary": "Publications, collaborations, and ongoing investigations in integrated circuits and semiconductors — dedicated to advancing knowledge and practical discovery.",
      "exp-professional-summary": "Real-world industry roles, consulting, and applied engineering work — bridging scientific rigor with technological impact.",
      "highlights-title": "Highlights",
      "portfolios-title": "Product Portfolios",
      "portfolios-subtitle": "Explore grouped deliverables from my professional and research trajectory.",
      "collab-title": "Professionals I've Worked With",
      "contact-title": "Contact",
      "contact-text": "Interested in working or collaborating with me?",
      "footer-name": "Kelvin Kung",
      "filter-all": "All",
      "filter-prof": "Professional",
      "filter-rese": "Research",
      "filter-acad": "Academic",
      "filter-time": "Timeline",
      "filter-time-title": "Timeline View",
      "filter-acco": "Accordion",
      "filter-acco-title": "Accordion View",
      "filter-inte": "Interactive",
      "filter-inte-title": "Interactive View",
      "filter-year-title": "Filter by Year",
      "stats-projects": "Projects",
      "stats-collaborators": "Collaborators",
      "stats-institutions": "Institutions",
      "brand-title": "Global Partners & Institutions",
      "hero-role": "Electrical and Electronics Engineer · VLSI Researcher · International Collaborator",
      "hero-cta": "View My Work",
      "hero-contact": "Get in Touch",
      "visitWebsite": "Visit Website",
      "countries": "Countries",
      "years-active": "Years Active",
      "internationalFootprint": "International Footprint",
      "internationalFootprintDescription": "Engineering, research and professional collaborations across universities, companies and organizations around the world.",
      "institutions": "Institutions",
      "institutionsDescription": "Universities, organizations, companies and communities that have shaped my academic, research and professional journey.",

    },
    es: {
      "name": "Kelvin Kung",
      "nav-about": "Acerca",
      "nav-exp": "Experiencia",
      "nav-projects": "Proyectos",
      "nav-contact": "Contacto",
      "about-title": "Kelvin Kung",
      "about-intro": "Kelvin Kung es Ingeniero Eléctrico y Electrónico, actualmente cursando un Máster en el Instituto Tecnológico de Kyushu (KYUTECH), investigando metodologías de prueba de Integración a Muy Gran Escala (VLSI).",
      "about-body": "Kelvin trabajó en la Universidad Tecnológica de Panamá (UTP) de 2022 a 2025, liderando el diseño de sistemas eléctricos de alta tensión con énfasis en la innovación aplicada. Diseñó e instaló infraestructura eléctrica compleja — protección contra rayos, sistemas de puesta a tierra y compensación de potencia reactiva — y estableció puntos de referencia nacionales para el monitoreo eléctrico universitario mediante SCADA y Power BI.",
      "about-body1": "Realizó y coordinó campañas de análisis de calidad de energía en los sectores público y privado a nivel nacional, con experiencia directa en sistemas de distribución de 13,8 kV.",
      "about-body2": "En el ámbito electrónico, su trabajo abarca teleoperación electromecánica, análisis hiperespectral para agricultura de precisión y la coautoría de la primera patente panameña de circuitos semiconductores nanoeléctricos. Ha contribuido a conferencias IEEE y publicaciones en Neurocomputing (Elsevier).",
      "about-body3": "En 2023 y 2024, Kelvin fue juez internacional en competencias RoboCup Jr. en Europa y América. Ha construido kits de robótica de bajo costo para escuelas públicas y liderado proyectos de tecnología asistiva, incluyendo una silla de ruedas inteligente para personas parapléjicas.",
      "about-conclusion": "Licenciatura en Ingeniería Eléctrica y Electrónica — Universidad Tecnológica de Panamá (2022).",
      "exp-title": "Experiencia",
      "exp-academic": "Académico",
      "exp-research": "Investigación",
      "exp-professional": "Profesional",
      "exp-academic-summary": "Títulos, enseñanza y logros académicos en Ingeniería Eléctrica y Electrónica — promoviendo la innovación mediante la educación y la mentoría.",
      "exp-research-summary": "Publicaciones, colaboraciones e investigaciones en circuitos integrados y semiconductores — dedicados al avance del conocimiento y el descubrimiento práctico.",
      "exp-professional-summary": "Roles en la industria, consultoría y trabajo de ingeniería aplicada — uniendo el rigor científico con el impacto tecnológico.",
      "highlights-title": "Destacados",
      "portfolios-title": "Portafolios de Productos",
      "portfolios-subtitle": "Explore los productos agrupados de mi trayectoria profesional e investigadora.",
      "collab-title": "Profesionales con los que he colaborado",
      "contact-title": "Contacto",
      "contact-text": "¿Interesado en trabajar o colaborar conmigo?",
      "footer-name": "Kelvin Kung",
      "filter-all": "Todos",
      "filter-prof": "Profesional",
      "filter-rese": "Investigación",
      "filter-acad": "Académico",
      "filter-time": "Cronológico",
      "filter-time-title": "Vista Cronológica",
      "filter-acco": "Acordeón",
      "filter-acco-title": "Vista Acordeón",
      "filter-inte": "Interactivo",
      "filter-inte-title": "Vista Interactiva",
      "filter-year-title": "Filtrar por Año",
      "stats-projects": "Proyectos",
      "stats-collaborators": "Colaboradores",
      "stats-institutions": "Instituciones",
      "brand-title": "Alianzas Globales e Instituciones",
      "hero-role": "Ingeniero Eléctrico y Electrónico · Investigador VLSI · Colaborador Internacional",
      "hero-cta": "Ver Mi Trabajo",
      "hero-contact": "Contactar",
      "visitWebsite": "Visitar Sitio Web",
      "countries": "Países",
      "years-active": "Años activos",
      "internationalFootprint": "Huella Internacional",
      "internationalFootprintDescription": "Colaboraciones de ingeniería, investigación y profesionales en universidades, empresas y organizaciones de todo el mundo.",
      "institutions": "Instituciones",
      "institutionsDescription": "Universidades, organizaciones, empresas y comunidades que han dado forma a mi trayectoria académica, investigadora y profesional."
    },
    zh: {
      "name": "龚颖贤",
      "nav-about": "关于",
      "nav-exp": "经验",
      "nav-projects": "项目",
      "nav-contact": "联系",
      "about-title": "龚颖贤",
      "about-intro": "龚颖贤是一名电气与电子工程师，目前就读于九州工业大学（KYUTECH），攻读硕士学位，研究超大规模集成电路（VLSI）测试方法。",
      "about-body": "颖贤于2022年至2025年在巴拿马科技大学（UTP）工作，主导高压电气系统设计，注重实际应用创新。他设计并安装了复杂的电气基础设施，涵盖防雷系统、接地系统和无功补偿系统，并利用SCADA和Power BI为全国高校电力监控树立了标杆。",
      "about-body1": "他在全国公共与私营部门开展并协调了电能质量分析活动，并在13.8kV配电系统方面拥有丰富的实践经验。",
      "about-body2": "在电子领域，其工作涉及机电遥操作、农业精准高光谱分析以及巴拿马首个纳米电气半导体电路专利的联合开发。他为IEEE会议及《神经计算》（爱思唯尔）期刊贡献了多篇论文。",
      "about-body3": "2023年和2024年，颖贤担任欧洲和美洲RoboCup Jr.大赛国际裁判。他还为公立学校制作了低成本机器人套件，并主导开展了辅助技术项目，包括为截瘫患者开发智能轮椅系统。",
      "about-conclusion": "电气与电子工程理学学士 — 巴拿马科技大学（2022年）。",
      "exp-title": "经验",
      "exp-academic": "学术",
      "exp-research": "研究",
      "exp-professional": "职业",
      "exp-academic-summary": "电气与电子工程领域的学位、教学和学术成就——通过教育和指导促进创新。",
      "exp-research-summary": "集成电路与半导体领域的论文、合作研究及持续探索——致力于推动知识进步与实践发现。",
      "exp-professional-summary": "实际行业角色、咨询及应用工程工作——将科学严谨性与技术影响力相结合。",
      "highlights-title": "亮点",
      "portfolios-title": "产品组合",
      "portfolios-subtitle": "探索我职业与研究轨迹中的分组交付成果。",
      "collab-title": "合作过的专业人士",
      "contact-title": "联系",
      "contact-text": "有兴趣与我合作吗？",
      "footer-name": "龚颖贤",
      "filter-all": "全部",
      "filter-prof": "职业",
      "filter-rese": "研究",
      "filter-acad": "学术",
      "filter-time": "时间线",
      "filter-time-title": "时间线视图",
      "filter-acco": "折叠",
      "filter-acco-title": "折叠视图",
      "filter-inte": "交互",
      "filter-inte-title": "交互视图",
      "filter-year-title": "按年份筛选",
      "stats-projects": "项目",
      "stats-collaborators": "合作者",
      "stats-institutions": "机构",
      "brand-title": "全球合作伙伴与机构",
      "hero-role": "电气和电子工程师 · VLSI研究员 · 国际合作者",
      "hero-cta": "查看我的工作",
      "hero-contact": "联系我",
      "visitWebsite": "访问网站",
      "countries": "国家",
      "years-active": "活跃年数",
      "internationalFootprint": "国际足迹",
      "internationalFootprintDescription": "在全球范围内与大学、公司和组织进行工程、研究和专业合作。",
      "institutions": "机构",
      "institutionsDescription": "塑造我学术、研究和职业生涯的大学、组织、公司和社区。"
    },
    ja: {
      "name": "クン・ケルビン",
      "nav-about": "概要",
      "nav-exp": "経験",
      "nav-projects": "プロジェクト",
      "nav-contact": "連絡先",
      "about-title": "クン・ケルビン",
      "about-intro": "クン・ケルビンは電気電子工学エンジニアであり、現在九州工業大学（KYUTECH）で超大規模集成回路（VLSI）テスト手法を研究する修士課程に在籍しています。",
      "about-body": "ケルビンは2022年から2025年までパナマ工科大学（UTP）に勤務し、高電圧電気システムの設計を主導しました。避雷システム、接地システム、無効電力補償システムを含む複雑な電気インフラを設計・設置し、SCADAとPower BIを活用して全国的な大学電力監視の基準を確立しました。",
      "about-body1": "全国の公共・民間部門において電力品質分析キャンペーンを実施・指揮し、13.8kV配電システムに関する実践的専門知識を持っています。",
      "about-body2": "電子工学の分野では、電気機械遠隔操作、精密農業のための高スペクトル分析、パナマ初のナノ電気半導体回路特許の共同開発に携わってきました。IEEEカンファレンスや Neurocomputing（Elsevier）誌への論文投稿実績もあります。",
      "about-body3": "2023年と2024年、ケルビンはヨーロッパと南北アメリカで開催されたRoboCup Jr.競技会の国際審査員を務めました。公立学校へ低コストのロボットキットを提供し、対麻痺者向けスマート車椅子システムなどの支援技術プロジェクトを主導してきました。",
      "about-conclusion": "電気電子工学理学士 — パナマ工科大学（2022年）。",
      "exp-title": "経験",
      "exp-academic": "学術",
      "exp-research": "研究",
      "exp-professional": "プロフェッショナル",
      "exp-academic-summary": "電気電子工学における学位・教育・学術的業績 — 教育とメンターシップを通じたイノベーションの推進。",
      "exp-research-summary": "集積回路と半導体に関する出版物、共同研究、継続中の研究 — 知識の進歩と実践的発見に尽力。",
      "exp-professional-summary": "実際の産業界での役割、コンサルティング、応用工学 — 科学的厳密さと技術的影響力の融合。",
      "highlights-title": "ハイライト",
      "portfolios-title": "製品ポートフォリオ",
      "portfolios-subtitle": "私の職業・研究の軌跡からグループ化された成果物をご覧ください。",
      "collab-title": "共同研究した専門家",
      "contact-title": "連絡先",
      "contact-text": "一緒に働いたり協力したりしませんか？",
      "footer-name": "クン・ケルビン",
      "filter-all": "すべて",
      "filter-prof": "専門分野",
      "filter-rese": "研究",
      "filter-acad": "学術",
      "filter-time": "タイムライン",
      "filter-time-title": "タイムライン表示",
      "filter-acco": "アコーディオン",
      "filter-acco-title": "アコーディオン表示",
      "filter-inte": "インタラクティブ",
      "filter-inte-title": "インタラクティブ表示",
      "filter-year-title": "年別でフィルタリング",
      "stats-projects": "プロジェクト",
      "stats-collaborators": "協力者",
      "stats-institutions": "機構",
      "brand-title": "連携機関・ブランド",
      "hero-role": "電気・電子エンジニア · VLSI研究者 · 国際コラボレーター",
      "hero-cta": "作品を見る",
      "hero-contact": "お問い合わせ",
      "visitWebsite": "ウェブサイトを見る",
      "countries": "国",
      "years-active": "活動年数",
      "internationalFootprint": "国際的な足跡",
      "internationalFootprintDescription": "世界中の大学、企業、組織とのエンジニアリング、研究、専門的なコラボレーション。",
      "institutions": "機関",
      "institutionsDescription": "私の学術、研究、職業の軌跡を形作った大学、組織、企業、コミュニティ。"
    },
  };

  const PORTFOLIO_COVERS = {
    "Robotics": "images/thumbnails/labsi_insight.webp",
    "Dashboards": "images/thumbnails/dashboard.webp",
    "Programming": "images/thumbnails/aplicacion_transporte.webp",
    "Electronics": "images/thumbnails/PCB1.webp",
    "Smart Systems": "images/thumbnails/analog.webp",
    "Research & Engineering": "images/thumbnails/semiconductor.webp",
  };

  const PORTFOLIO_META = {
    "Robotics": { desc: { en: "Cutting-edge electromechanical systems and automated robots driving the future of industry.", es: "Sistemas electromecánicos de vanguardia y máquinas automatizadas que impulsan el futuro de la industria.", zh: "推动行业未来的尖端机电系统和自动化机器。", ja: "産業の未来を牽引する最先端の電気機械システムと自動化機械。" } },
    "Dashboards": { desc: { en: "Robust SCADA monitoring, Power BI analytics, and data visualization bridging hardware with human insight.", es: "Monitoreo SCADA robusto, análisis con Power BI y visualización de datos que une hardware con conocimiento humano.", zh: "强大的SCADA监控、Power BI分析和数据可视化。", ja: "堅牢なSCADA監視、Power BI分析、データ可視化。" } },
    "Programming": { desc: { en: "Scalable software solutions — from enterprise-level cloud integrations to precision embedded logic.", es: "Soluciones de software escalables — desde integraciones empresariales en la nube hasta lógica embebida de precisión.", zh: "从企业级云集成到精密嵌入式逻辑的可扩展软件解决方案。", ja: "企業規模のクラウド統合から精密な組み込みロジックまでのスケーラブルなソフトウェアソリューション。" } },
    "Electronics": { desc: { en: "High-precision PCBs, embedded systems, and advanced energy technologies solving real engineering challenges.", es: "PCBs de alta precisión, sistemas embebidos y tecnologías energéticas avanzadas que resuelven desafíos reales.", zh: "解决真实工程挑战的高精度PCB、嵌入式系统和先进能源技术。", ja: "現実の工学的課題を解決する高精度PCB、組み込みシステム、先進エネルギー技術。" } },
    "Smart Systems": { desc: { en: "Intelligent analytics, real-time sensing, and algorithm development bridging research with practical utility.", es: "Análisis inteligente, sensado en tiempo real y desarrollo de algoritmos que unen la investigación con la aplicación práctica.", zh: "连接研究与实用价值的智能分析、实时感知及算法开发。", ja: "研究と実用性を結びつけるインテリジェントな分析、リアルタイムセンシング、アルゴリズム開発。" } },
    "Research & Engineering": { desc: { en: "Specialized R&D pushing boundaries in semiconductor fabrication, VLSI testing, and scientific publication.", es: "I+D especializada que amplía los límites en fabricación de semiconductores, pruebas VLSI y publicaciones científicas.", zh: "半导体制造、VLSI测试和科学发表领域前沿的专项研发。", ja: "半導体製造、VLSIテスト、科学出版の境界を押し広げる専門的なR&D。" } },
  };

  /* ── State ─────────────────────────────────────────────────────────── */
  let _lang = "en";
  let _data = [], _visible = [], _filtered = [];
  let _collabs = [], _institutions = [], _locations = [];
  let _activeCategory = "all";
  let _activeYear = "all";

  /* ── DOM & Formatting Helpers ──────────────────────────────────────── */
  const $ = selector => document.querySelector(selector);
  const $$ = selector => document.querySelectorAll(selector);

  const t = key => (I18N?.[_lang]?.[key] ?? I18N?.en?.[key] ?? key);

  const tF = field => {
    if (field && typeof field === "object" && !Array.isArray(field)) {
      return field[_lang] ?? Object.values(field)[0] ?? "";
    }
    return field ?? "";
  };

  const formatDate = dateStr => {
    if (!dateStr) return "";
    const raw = dateStr.toLowerCase() === "today" ? new Date() : new Date(dateStr);
    if (isNaN(raw.getTime())) return dateStr;

    const localeMap = { ja: "ja-JP", zh: "zh-CN", es: "es-ES", en: "en-US" };
    return new Intl.DateTimeFormat(localeMap[_lang] || "en-US", {
      year: "numeric", month: "short", day: "numeric"
    }).format(raw);
  };

  const parseDate = dateStr => (dateStr || "").toLowerCase() === "today" ? new Date() : new Date(dateStr || 0);
  const sortByDate = arr => [...arr].sort((a, b) => parseDate(b.finish) - parseDate(a.finish));

  // const getCatEn = item => typeof item.category === "object" ? item.category.en : item.category;

  const getCatEn = item => {
    const category = item.category;

    if (category && typeof category === "object") {
      return category.en || Object.values(category)[0] || "Other";
    }

    return category || "Other";
  };


  const renderLinks = links => {
    if (!links || typeof links !== "object" || !Object.keys(links).length) return "";
    return `<div class="btn-group">${Object.entries(links)
      .map(([label, url]) => `<a href="${url.url}" target="_blank" rel="noopener" class="btn btn-sm">More info — ${label}</a>`)
      .join("")}</div>`;
  };

  function isEntryValid(entry) {
    if (!entry.visible || !entry.id) return false;
    const c = entry.content;
    return Boolean(c && typeof c === "object" && ((c.problem && c.approach && c.outcome) || c.details));
  }

  /* ── Lazy Load Observer ────────────────────────────────────────────── */
  const lazyObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const img = entry.target;
        if (img.dataset.src) {
          img.src = img.dataset.src;
          img.removeAttribute("data-src");
        }
        lazyObserver.unobserve(img);
      }
    });
  }, { rootMargin: "200px" });

  const activateLazy = () => $$("img[data-src]").forEach(img => lazyObserver.observe(img));

  /* ── Stats Counter Animation ───────────────────────────────────────── */
  function setupStats(stats) {
    const section = $("#stats-section");
    if (!section) return;

    const animateCount = (el, endVal) => {
      if (!el) return;
      let start = null;
      const fmt = new Intl.NumberFormat(_lang);
      const step = now => {
        start ??= now;
        const progress = Math.min((now - start) / 1800, 1);
        el.textContent = fmt.format(Math.floor(progress * endVal));
        if (progress < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };

    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      animateCount($("#count-projects"), stats.projects);
      animateCount($("#count-collabs"), stats.collaborators);
      animateCount($("#count-institutions"), stats.institutions);
      animateCount($("#count-countries"), stats.countries);
      observer.unobserve(section);
    }, { threshold: 0.4 });

    observer.observe(section);
  }

  /* ── Hero Mosaic ───────────────────────────────────────────────────── */
  function renderHero() {
    const grid = $("#tileGrid");
    if (!grid || !_visible.length) return;

    const heroImgs = sortByDate(_visible.filter(e => e.profile_image))
      .map(e => e.profile_image)
      .slice(0, 30);

    grid.innerHTML = [...heroImgs, ...heroImgs]
      .map(src => `<div class="tile"><img data-src="${src}" src="" alt="Portfolio thumbnail" loading="lazy" /></div>`)
      .join("");

    activateLazy();
  }

  /* ── Highlights Section ──────────────────────────────────────────── */
  function renderHighlights() {
    const container = $("#highlights-container");
    if (!container) return;

    const highlights = sortByDate(_visible.filter(e => e.highlight))
      .sort((a, b) => a.highlight - b.highlight);

    container.innerHTML = highlights.map(item => `
      <article class="highlight-card clickable-card" data-href="details.html?projectId=${item.id}">
        <div class="highlight-image">
          <img data-src="${item.profile_image || ''}" src="" alt="${tF(item.title)}" loading="lazy">
        </div>
        <div class="highlight-content">
          <span class="highlight-badge category-${getCatEn(item)}">${tF(item.category)}</span>
          <h3>${tF(item.title)}</h3>
          <p>${tF(item.summary) || ""}</p>
          <p class="highlight-meta">${tF(item.institution)} · ${formatDate(item.finish)}</p>
        </div>
      </article>
    `).join("");

    activateLazy();
  }

  /* ── Institutions Section ────────────────────────────────────────── */
  function renderInstitutions(institutions) {
    const container = $("#institutions-grid");
    if (!container) return;

    container.innerHTML = institutions.map(inst => {
      const name = tF(inst.name);
      return `
        <article class="institution-card">
          <div class="institution-logo-wrapper">
            <img src="${inst.logo}" alt="${name} logo" loading="lazy">
          </div>
          <div class="institution-info">
            <h3>${name}</h3>
            <span class="institution-type">${tF(inst.type)}</span>
            <p>${tF(inst.summary) || tF(inst.description) || ""}</p>
          </div>
          ${inst.website ? `<a href="${inst.website}" target="_blank" rel="noopener noreferrer" class="institution-link">${t("visitWebsite") || "Visit Website"}</a>` : ""}
        </article>
      `;
    }).join("");
  }

  /* ── Global Experience / Globe 3D ────────────────────────────────── */
  function renderGlobalExperience(projects, locations) {
    const globeElement = $("#globe");
    const infoPanel = $("#globe-info-panel");
    if (!globeElement || typeof window.Globe !== "function") return;

    const globe = window.Globe()(globeElement)
      .globeImageUrl("//unpkg.com/three-globe/example/img/earth-night.jpg")
      .backgroundColor("rgba(0,0,0,0)")
      .showAtmosphere(false)
      .atmosphereColor("#4fc3f7")
      .atmosphereAltitude(0.25);

    const points = locations.map(loc => ({
      ...loc,
      projectCount: projects.filter(p => p.location === loc.id).length
    }));

    globe.pointsData(points)
      .pointLat("lat")
      .pointLng("lng")
      .pointAltitude(0.08)
      .pointRadius(0.35)
      .pointColor(() => "#4fc3f7")
      .onPointHover(point => {
        if (point) {
          globe.controls().autoRotate = false;
          if (infoPanel) {
            infoPanel.innerHTML = `<h3>${point.city}</h3><p>${point.country}</p><span>${point.projectCount} Projects</span>`;
            infoPanel.classList.add("active");
          }
        } else {
          globe.controls().autoRotate = true;
          infoPanel?.classList.remove("active");
        }
      });

    globe.controls().autoRotate = true;
    globe.controls().autoRotateSpeed = 0.4;
  }

  /* ── Portfolios Carousel ─────────────────────────────────────────── */
  function renderPortfolios() {
    const track = $("#portfolios-track");
    if (!track) return;

    const counts = {};
    _visible.forEach(d => {
      const cat = getCatEn(d);
      if ((cat === "Research" || cat === "Professional") && d.Product) {
        counts[d.Product] = (counts[d.Product] || 0) + 1;
      }
    });

    const products = Object.keys(counts);
    if (!products.length) return;

    track.innerHTML = products.map(prodName => {
      const meta = PORTFOLIO_META?.[prodName] || PORTFOLIO_META?.["Research & Engineering"] || {};
      const cover = PORTFOLIO_COVERS?.[prodName] || "images/thumbnails/research_1.webp";

      return `
        <div class="portfolio-card" data-product="${prodName}">
          <div class="p-img-wrapper">
            <img data-src="${cover}" src="" alt="${prodName}" loading="lazy">
          </div>
          <div class="p-content">
            <h3>${prodName}</h3>
            <p>${tF(meta.desc)}</p>
            <span class="p-count">${counts[prodName]} ${counts[prodName] === 1 ? "project" : "projects"}</span>
          </div>
        </div>`;
    }).join("");

    track.querySelectorAll(".portfolio-card").forEach(card => {
      card.addEventListener("click", () => {
        window.open(`portfolio_summary.html?product=${encodeURIComponent(card.dataset.product)}`, "_blank");
      });
    });

    activateLazy();
  }

  /* ── Project View Renderers ───────────────────────────────────────── */

  function renderTimeline() {
    const container = $("#timeline-container");
    if (!container) return;

    container.innerHTML = sortByDate(_filtered).map((item, idx) => {
      const image = item.profile_image || "";
      const title = tF(item.title);
      const category = tF(item.category);
      const institution = tF(item.institution);
      const participation = tF(item.participation);

      const start = formatDate(item.start);
      const finish = formatDate(item.finish);

      return `
        <div class="timeline-item ${idx % 2 ? "right" : "left"}">

          <div class="timeline-content clickable-card category-${getCatEn(item)}"
               data-href="details.html?projectId=${item.id}">

            <div class="timeline-profile-image">
              ${image
          ? `<img data-src="${image}" src=""
                       alt="${title}" loading="lazy">`
          : ""}
            </div>

            <div class="timeline-card-content">

              <span class="card-badge category-${getCatEn(item)}">
                ${category}
              </span>

              <h3>${title}</h3>

              ${institution
          ? `<p class="institution">${institution}</p>`
          : ""}

              ${participation
          ? `<p class="participation">${participation}</p>`
          : ""}

              <p class="date">
                ${start}${finish ? ` — ${finish}` : ""}
              </p>

              ${renderLinks(item.links)}

            </div>
          </div>
        </div>`;
    }).join("");

    activateLazy();
  }


  /* ── Shared Project Helpers ───────────────────────────── */

  const getProjectInstitution = item => {
    const raw = item.institution;

    if (!raw) return "Other";

    const ids = Array.isArray(raw) ? raw : [raw];

    return ids.map(id => {
      const institution = _institutions?.[id];

      return institution
        ? tF(institution.name)
        : tF(id);
    }).join(", ");
  };

  const getProjectDateRange = item => {
    const start = formatDate(item.start);
    const finish = formatDate(item.finish);

    if (start && finish) return `${start} — ${finish}`;

    return start || finish || "";
  };

  const getProjectImage = item => {
    return item.profile_image || "";
  };

  const getProjectCategory = item => {
    return getCatEn(item).replace(/[^a-zA-Z0-9_-]/g, "");
  };


  /* ── Year Filtering ─────────────────────────────── */
  // Extract project year (prefer finish date, fallback to start date)
  function getProjectYear(item) {
    const date = item.finish || item.start;
    if (!date) return null;

    if (typeof date === "string") {
      const match = date.match(/\b(19|20)\d{2}\b/);
      if (match) return match[0];

      if (date.toLowerCase() === "today") {
        return String(new Date().getFullYear());
      }
    }

    const parsed = new Date(date);
    return isNaN(parsed) ? null : String(parsed.getFullYear());
  }


  // Generate year buttons and their project counts
  function renderYearFilters() {
    const container = $("#year-filters");
    if (!container) return;

    const categoryProjects = _activeCategory === "all"
      ? _visible
      : _visible.filter(item => getCatEn(item) === _activeCategory);

    const yearCounts = {};

    categoryProjects.forEach(item => {
      const year = getProjectYear(item);
      if (year) {
        yearCounts[year] = (yearCounts[year] || 0) + 1;
      }
    });

    const years = Object.keys(yearCounts)
      .sort((a, b) => Number(b) - Number(a));

    // Reset if the selected year no longer exists in this category
    if (_activeYear !== "all" && !yearCounts[_activeYear]) {
      _activeYear = "all";
    }

    const total = categoryProjects.length;

    container.innerHTML = `
    <button class="btn year-btn ${_activeYear === "all" ? "active-btn" : ""}"
            data-year="all">
      All <span class="year-count">${total}</span>
    </button>

    ${years.map(year => `
      <button class="btn year-btn ${_activeYear === year ? "active-btn" : ""}"
              data-year="${year}">
        ${year} <span class="year-count">${yearCounts[year]}</span>
      </button>
    `).join("")}
  `;
  }


  // Apply both filters together
  function applyProjectFilters() {
    _filtered = _visible.filter(item => {
      const categoryMatch =
        _activeCategory === "all" ||
        getCatEn(item) === _activeCategory;

      const yearMatch =
        _activeYear === "all" ||
        getProjectYear(item) === _activeYear;

      return categoryMatch && yearMatch;
    });

    renderActiveView();
  }


  // Category filter
  function filterData(category) {
    _activeCategory = category;

    renderYearFilters();
    applyProjectFilters();
  }


  // Year filter
  function filterByYear(year) {
    _activeYear = year;

    renderYearFilters();
    applyProjectFilters();
  }

  function renderAccordion() {
    const container = $("#accordion-container");
    if (!container) return;

    if (!_filtered.length) {
      container.innerHTML = '<p class="text-muted">No projects found.</p>';
      return;
    }

    const groups = {};

    _filtered.forEach(item => {
      const institution = getProjectInstitution(item);
      (groups[institution] ||= []).push(item);
    });

    container.innerHTML = Object.entries(groups).map(([inst, items]) => `
        <div class="accordion-category">

            <h3>
                ${inst}
                <span class="acc-count">${items.length}</span>
            </h3>

            <div class="accordion-items">

                ${sortByDate(items).map(item => `
                    <div class="accordion-project clickable-card category-${getProjectCategory(item)}"
                         data-href="details.html?projectId=${item.id}">

                        ${getProjectImage(item) ? `
                            <div class="accordion-profile-image">
                                <img data-src="${getProjectImage(item)}"
                                     src=""
                                     alt="${tF(item.title)}"
                                     loading="lazy">
                            </div>
                        ` : ""}

                        <h4>${tF(item.title)}</h4>

                        <p class="institution">
                            ${tF(item.category)}
                        </p>

                        <p>
                            <strong>${tF(item.participation) || ""}</strong>
                        </p>

                        <p class="date">
                            ${getProjectDateRange(item)}
                        </p>

                        ${renderLinks(item.links)}

                    </div>
                `).join("")}

            </div>
        </div>
    `).join("");

    container.querySelectorAll(".accordion-category h3").forEach(h3 => {
      h3.addEventListener("click", () => {
        h3.nextElementSibling?.classList.toggle("show");
      });
    });

    activateLazy();
  }



  function renderInteractive() {
    const container = $("#interactive-container");
    if (!container) return;

    if (!_filtered.length) {
      container.innerHTML = '<p class="text-muted">No projects found.</p>';
      return;
    }

    container.innerHTML = sortByDate(_filtered).map(item => `
        <div class="interactive-card clickable-card category-${getProjectCategory(item)}"
             data-href="details.html?projectId=${item.id}">

            ${getProjectImage(item) ? `
                <div class="interactive-profile-image">
                    <img data-src="${getProjectImage(item)}"
                         src=""
                         alt="${tF(item.title)}"
                         loading="lazy">
                </div>
            ` : ""}

            <div class="card-content">

                <span class="card-badge category-${getProjectCategory(item)}">
                    ${tF(item.category)}
                </span>

                <h4>${tF(item.title)}</h4>

                <p class="institution">
                    ${getProjectInstitution(item)}
                </p>

                <p class="participation">
                    ${tF(item.participation) || ""}
                </p>

                <p class="dates">
                    ${getProjectDateRange(item)}
                </p>

                ${renderLinks(item.links)}

            </div>
        </div>
    `).join("");

    activateLazy();
  }


  function renderActiveView() {
    if ($("#timeline-view.active")) renderTimeline();
    else if ($("#accordion-view.active")) renderAccordion();
    else renderInteractive();
  }

  /* ── Collaborators ───────────────────────────────────────────────── */
  function renderCollaborators(collabs) {
    const container = $("#collab-grid");
    if (!container) return;

    // Only display collaborators with a profile image
    const visibleCollabs = collabs.filter(c =>
      typeof c.image_url === "string" &&
      c.image_url.trim() !== ""
    );

    container.innerHTML = visibleCollabs.map(item => {
      const web = item.webpage?.trim();
      return `
        <article class="institution-card${web ? " clickable-card" : ""}">
          <div class="institution-logo-wrapper  ">
            ${item.image_url ? `<img data-src="${item.image_url}" src="" alt="${tF(item.name)}" loading="lazy">` : ""}
          </div>
          <div class="institution-info">
            <h3>${tF(item.name)}</h3>
            <span class="institution-type">${tF(item.title)}</span>
            <p>${[tF(item.branch), tF(item.university), tF(item.country)].filter(Boolean).join(", ")}</p>
          </div>
          ${web ? `<a href="${web}" target="_blank" rel="noopener noreferrer" class="institution-link">${t("visitWebsite") || "Visit Website"}</a>` : ""}
        </article>`;
    }).join("");

    activateLazy();
  }

  /* ── Translations & UI State Update ─────────────────────────────── */
  function updateFooter() {
    const emailLink = $("#footer-email");
    const githubLink = $("#footer-github");
    if (!emailLink || !githubLink) return;

    const isAsianLang = _lang === "zh" || _lang === "ja";
    emailLink.href = isAsianLang ? "mailto:kung-gomez-kelvin2604@mail.kyutech.jp" : "mailto:kelvin.kung@utp.ac.pa";
    githubLink.href = isAsianLang ? "https://github.com/Kung-Kelvin" : "https://github.com/kelvinutp";
  }

  function applyTranslations() {
    $$("[data-lang]").forEach(el => {
      const translation = t(el.dataset.lang);
      if (translation) el.innerHTML = translation;
    });
  }

  function refreshAllViews() {
    applyTranslations();
    updateFooter();
    renderHighlights();
    renderPortfolios();

    renderYearFilters();
    renderActiveView();

    renderCollaborators(_collabs);
    renderInstitutions(_institutions);
    renderGlobalExperience(_data, _locations);
  }

  /* ── Filter / View Switchers ─────────────────────────────────────── */
  function filterData(category) {
    _filtered = category === "all" ? [..._visible] : _visible.filter(i => getCatEn(i) === category);
    renderActiveView();
  }

  function switchViewMode(mode) {
    ["timeline", "accordion", "interactive"].forEach(v => {
      $(`#${v}-view`)?.classList.toggle("active", v === mode);
    });
    renderActiveView();
  }

  /* ── Language Detection ──────────────────────────────────────────── */
  function detectLang() {
    const nav = navigator.language || "";
    if (nav.startsWith("zh")) return "zh";
    if (nav.startsWith("ja")) return "ja";
    if (nav.startsWith("es")) return "es";
    return "en";
  }

  /* ── App Initialization ──────────────────────────────────────────── */
  async function init() {
    const langSelect = $("#lang-select");
    if (langSelect) _lang = langSelect.value;

    const yearEl = $("#year");
    if (yearEl) yearEl.textContent = new Date().getFullYear();

    const [entries, collabs, institutionData, locations] = await Promise.all([
      fetch("data/information.json").then(r => r.json()),
      fetch("data/collaborators.json").then(r => r.json()),
      fetch("data/institutions.json").then(r => r.json()),
      fetch("data/locations.json").then(r => r.json())
    ]);

    _data = entries;
    _visible = entries.filter(isEntryValid);
    _filtered = [..._visible];
    _collabs = collabs;
    _institutions = institutionData;
    _locations = locations;

    refreshAllViews();
    renderHero();
    switchViewMode("timeline");

    setupStats({
      projects: _data.length,
      collaborators: collabs.length,
      institutions: _institutions.length,
      countries: new Set(locations.map(l => l.country)).size
    });
  }

  /* ── Event Handlers ──────────────────────────────────────────────── */
  document.addEventListener("DOMContentLoaded", () => {
    const langSelect = $("#lang-select");
    if (langSelect) {
      langSelect.value = detectLang();
      _lang = langSelect.value;
      langSelect.addEventListener("change", () => {
        _lang = langSelect.value;
        refreshAllViews();
      });
    }

    // Global Delegated Click Listener
    document.addEventListener("click", e => {
      // Category Filters
      const filterBtn = e.target.closest("[data-filter]");
      if (filterBtn) {
        $$("[data-filter]").forEach(b => b.classList.remove("active-btn"));
        filterBtn.classList.add("active-btn");
        filterData(filterBtn.dataset.filter);
        return;
      }

      // View Mode Switches
      const viewBtn = e.target.closest("[data-view]");
      if (viewBtn) {
        $$("[data-view]").forEach(b => b.classList.remove("active-btn"));
        viewBtn.classList.add("active-btn");
        switchViewMode(viewBtn.dataset.view);
        return;
      }

      // Mobile Menu Toggle
      const menuBtn = e.target.closest("#menu-toggle");
      if (menuBtn) {
        const navLinks = $("#nav-links");
        const isOpen = navLinks?.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", Boolean(isOpen));
        return;
      }
      // Year Filters
      const yearBtn = e.target.closest("[data-year]");
      if (yearBtn) {
        filterByYear(yearBtn.dataset.year);
        return;
      }

      // Clickable Cards Navigation
      if (e.target.closest("a, button, select")) return;
      const card = e.target.closest(".clickable-card");
      if (card?.dataset.href) {
        window.open(card.dataset.href, "_blank");
      }
    });

    // Sticky Navbar Scroll Effect
    window.addEventListener("scroll", () => {
      $(".header")?.classList.toggle("scrolled", window.scrollY > 50);
    });

    init().catch(err => console.error("[Portfolio] Initialization failed:", err));
  });

  return { filterData, switchViewMode };
})();