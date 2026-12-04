// Version française, polices agrandies pour la projection -> NotebookLM_Presentation_FR.pptx
// Run: NODE_PATH=<dir>/node_modules APPLY_THEME=<pptx skill>/scripts/apply_theme.js node build_deck_fr.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const md = require("react-icons/md");
const { applyTheme } = require(process.env.APPLY_THEME);

const DIR = __dirname;
const SHOT = (n) => path.join(DIR, "screenshots", (n.startsWith("video2_") ? "" : "video_") + n + ".png");
const OUT = path.join(DIR, "NotebookLM_Presentation_FR.pptx");

const THEME = {
  name: "Notebook Violet",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C1A33", lt1: "FFFFFF", dk2: "2B2570", lt2: "F2F0FA",
    accent1: "5B3FD6", accent2: "0E8F86", accent3: "C97A12", accent4: "D9485F",
    accent5: "3478D6", accent6: "5E5A78", hlink: "5B3FD6", folHlink: "2B2570",
  },
};
const HEX = THEME.colors;

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
async function imgSize(p) { const m = await sharp(p).metadata(); return { w: m.width, h: m.height }; }

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "NotebookLM : votre assistant de recherche IA";
  pres.lang = "fr-FR";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  pres.defineSlideMaster({ title: "Dark", background: { color: HEX.dk1 }, objects: [] });
  pres.defineSlideMaster({
    title: "Content", background: { color: HEX.lt1 },
    margin: [0.5, 0.6, 0.5, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 9.5, h: 0.95, fontSize: 38, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 }, text: "" } },
      { text: { text: "NotebookLM  ·  désormais Gemini Notebook", options: { x: 0.6, y: 6.98, w: 6, h: 0.35, fontSize: 12, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: 12.05, y: 6.98, w: 0.7, h: 0.35, fontSize: 12, color: C.accent6, align: "right" },
  });

  const TAGS = {
    video: { text: "Source : vidéos", fill: C.accent2 },
    web: { text: "Source : web", fill: C.accent3 },
    both: { text: "Vidéos + web", fill: C.accent1 },
  };
  function tag(s, kind) {
    const t = TAGS[kind];
    s.addText(t.text, { objectName: "Étiquette source", x: 10.55, y: 0.52, w: 2.2, h: 0.5, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, fill: { color: t.fill }, color: C.background1, fontSize: 15, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  }
  async function framed(s, file, x, y, w, name, maxH) {
    const sz = await imgSize(file);
    let h = (w * sz.h) / sz.w;
    if (maxH && h > maxH) { h = maxH; w = (h * sz.w) / sz.h; }
    const pad = 0.08;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: name + " cadre", x: x - pad, y: y - pad, w: w + 2 * pad, h: h + 2 * pad, rectRadius: 0.1, fill: { color: C.background1 }, line: { color: C.background2, width: 1 }, shadow: { type: "outer", color: "2B2570", opacity: 0.18, blur: 10, offset: 3, angle: 90 } });
    s.addImage({ objectName: name, path: file, x, y, w, h, altText: name });
    return { x, y, w, h };
  }
  async function circleIcon(s, Comp, x, y, d, fill, name) {
    s.addShape(pres.shapes.OVAL, { objectName: name + " cercle", x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
    const p = d * 0.22;
    s.addImage({ objectName: name + " icône", data: await icon(Comp, "FFFFFF"), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p });
  }
  function numCircle(s, n, x, y, d, fill, name) {
    s.addText(String(n), { objectName: name, x, y, w: d, h: d, shape: pres.shapes.OVAL, fill: { color: fill }, color: C.background1, fontSize: Math.round(d * 32), bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  }
  function caption(s, text, x, y, w, color) {
    s.addText(text, { x, y, w, h: 0.4, fontSize: 15, color: color || C.accent6, margin: 0, isTextBox: true });
  }
  function twoLine(s, a, b, x, y, w, h, fa, fb, colB) {
    s.addText([{ text: a, options: { bold: true, fontSize: fa, color: C.text1, breakLine: true } }, { text: b, options: { fontSize: fb, color: colB || C.accent6 } }], { x, y, w, h, valign: "middle", margin: 0, isTextBox: true, paraSpaceAfter: 2 });
  }
  function content(section, title, kind) {
    const s = pres.addSlide({ masterName: "Content", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    if (kind) tag(s, kind);
    return s;
  }
  function card(s, name, x, y, w, h, fill) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: name, x, y, w, h, rectRadius: 0.15, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 } });
  }

  // ===== 1. Titre =====
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "Dark", sectionTitle: "Introduction" });
  s.addText("OUTILS D'IA  ·  PRÉSENTATION DE GROUPE", { x: 0.7, y: 1.0, w: 6.2, h: 0.45, fontSize: 16, bold: true, color: "F0A030", charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("NotebookLM : votre assistant de recherche IA", { x: 0.7, y: 1.6, w: 6.2, h: 2.4, fontFace: THEME.headFontFace, fontSize: 44, bold: true, color: C.background1, valign: "top", margin: 0, isTextBox: true });
  s.addText("Désormais appelé Gemini Notebook. Guide pour débutants : élèves, étudiants et enseignants", { x: 0.7, y: 4.05, w: 6.0, h: 1.05, fontSize: 22, color: "D8D4F5", margin: 0, isTextBox: true });
  s.addText([{ text: "Présenté par", options: { bold: true, color: "FFFFFF", breakLine: true } }, { text: "Omari Mohammed   ·   Mchimcha Anass", options: { color: "D8D4F5", breakLine: true } }, { text: "Faquihi Soumaya   ·   Amine Wissal", options: { color: "D8D4F5", breakLine: true } }, { text: "Sabri Ihsane   ·   Fatima-ezzahrae Mouiti", options: { color: "D8D4F5" } }], { x: 0.7, y: 5.2, w: 6.2, h: 1.75, fontSize: 20, paraSpaceAfter: 2, margin: 0, isTextBox: true });
  await framed(s, SHOT("01_landing_page"), 7.3, 1.7, 5.4, "Page d'accueil Gemini Notebook");
  caption(s, "La page d'accueil de Gemini Notebook", 7.3, 4.9, 5.4, "B9B4E2");
  s.addNotes("Bonjour à tous. Aujourd'hui, notre groupe va vous présenter NotebookLM, un outil d'intelligence artificielle gratuit de Google. En juillet 2026, Google l'a renommé Gemini Notebook : si vous le cherchez, vous verrez les deux noms, mais c'est le même outil. NotebookLM est comme un assistant de recherche : vous lui donnez vos propres documents et il vous aide à les comprendre. Nous allons voir comment commencer, ce qu'il peut créer pour vous, les nouveautés, un exemple concret de révision et ses limites.");

  // ===== 2. Définition =====
  s = content("Introduction", "Qu'est-ce que NotebookLM ?", "both");
  s.addText("Un carnet IA qui lit VOS sources et répond à partir d'elles, avec des citations.", { x: 0.6, y: 1.45, w: 6.4, h: 1.35, fontSize: 26, bold: true, color: C.accent1, valign: "top", margin: 0, isTextBox: true });
  const what = [
    [md.MdBusiness, "Créé par Google", "Google Labs, avec les modèles Gemini"],
    [md.MdDriveFileRenameOutline, "Nouveau nom : Gemini Notebook", "Depuis juillet 2026 : notebook.google.com"],
    [md.MdMoneyOff, "Gratuit pour commencer", "Un compte Google suffit"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 3.0 + i * 1.25;
    await circleIcon(s, what[i][0], 0.6, y, 0.9, [C.accent1, C.accent2, C.accent3][i], what[i][1]);
    twoLine(s, what[i][1], what[i][2], 1.75, y - 0.1, 5.3, 1.1, 22, 18);
  }
  await framed(s, SHOT("02_my_notebooks"), 7.4, 1.6, 5.3, "Mes carnets");
  caption(s, "Un carnet par sujet ou par projet", 7.4, 4.75, 5.3);
  s.addNotes("Alors, qu'est-ce que c'est ? NotebookLM est un carnet intelligent. Vous ajoutez vos propres sources, par exemple un chapitre de manuel, une page web ou une vidéo YouTube, et l'IA les lit. Quand vous posez une question, elle répond à partir de vos sources et vous montre exactement d'où vient chaque idée. Il a été créé par Google Labs et fonctionne avec les modèles Gemini. Depuis juillet 2026, il s'appelle Gemini Notebook, à l'adresse notebook.google.com. Il est gratuit avec un compte Google ; les abonnements payants Google AI augmentent seulement les limites. À droite, on voit la page d'accueil, avec un carnet par sujet.");

  // ===== 3. Pourquoi =====
  s = content("Introduction", "Pourquoi l'utiliser ?", null);
  const why = [
    [md.MdMenuBook, "Trop de choses à lire ?", "Des résumés rapides de chaque source"],
    [md.MdVerified, "Peur que l'IA invente ?", "Chaque réponse cite vos sources"],
    [md.MdQuiz, "Réviser prend du temps ?", "Fiches, quiz et guides en un clic"],
    [md.MdSchool, "Enseignants pressés ?", "Diapos, rapports et quiz à partir du cours"],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.65;
    card(s, "Carte " + (i + 1), x, y, 5.95, 2.4);
    await circleIcon(s, why[i][0], x + 0.35, y + 0.6, 1.1, [C.accent1, C.accent2, C.accent3, C.accent4][i], why[i][1]);
    twoLine(s, why[i][1], why[i][2], x + 1.75, y + 0.25, 3.95, 1.9, 25, 21, C.text2);
  }
  s.addNotes("Pourquoi l'utiliser ? D'abord, nous avons tous trop de choses à lire : NotebookLM fait un résumé de chaque source. Ensuite, beaucoup de gens ne font pas confiance à l'IA, parce qu'elle peut inventer. Ici, chaque réponse contient des petits numéros qui renvoient à la phrase exacte dans vos documents : on peut vérifier. Troisièmement, réviser prend du temps : en un clic, il crée des fiches, des quiz et des guides d'étude à partir de vos cours. Et pour les enseignants, il transforme le matériel de cours en diapositives, rapports et questions de quiz.");

  // ===== 4. Démarrer =====
  pres.addSection({ title: "Utilisation" });
  s = content("Utilisation", "Bien démarrer en 4 étapes", "both");
  const steps = [["Aller sur le site", "notebook.google.com"], ["Se connecter", "Compte Google ou compte scolaire"], ["Créer un carnet", "Cliquer sur « + Create new »"], ["Les 3 panneaux", "Sources · Chat · Studio"]];
  steps.forEach((st, i) => {
    const y = 1.6 + i * 1.3;
    numCircle(s, i + 1, 0.6, y, 0.8, C.accent1, "Étape " + (i + 1));
    twoLine(s, st[0], st[1], 1.6, y - 0.15, 3.9, 1.1, 23, 18);
  });
  await framed(s, SHOT("03_new_notebook_three_panels"), 5.75, 1.7, 6.95, "Nouveau carnet vide");
  [["Sources", 5.85], ["Chat", 8.55], ["Studio", 11.2]].forEach(([t, x]) => s.addText(t, { x, y: 5.85, w: 1.4, h: 0.5, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.25, fill: { color: C.accent1 }, color: C.background1, fontSize: 17, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true }));
  s.addNotes("Commençons. Première étape : allez sur notebook.google.com. L'ancienne adresse, notebooklm.google.com, redirige automatiquement vers le nouveau site. Deuxième étape : connectez-vous avec votre compte Google ou votre compte scolaire. Troisième étape : cliquez sur Create new pour créer un carnet. Quatrième étape : vous voyez trois panneaux. À gauche, Sources, où l'on met ses documents. Au milieu, le Chat, où l'on pose ses questions. À droite, le Studio, où l'on crée des podcasts, des quiz, des cartes mentales et plus encore.");

  // ===== 5. Sources =====
  s = content("Utilisation", "Ajouter des sources", "both");
  await framed(s, SHOT("04_add_sources_dialog"), 0.7, 1.6, 5.0, "Fenêtre Ajouter des sources");
  caption(s, "Cliquer sur « + Add sources »", 0.7, 5.7, 5.0);
  const src = [[md.MdPictureAsPdf, "PDF et Word"], [md.MdLanguage, "Sites web"], [md.MdOndemandVideo, "Liens YouTube"], [md.MdDescription, "Google Docs, Slides"], [md.MdContentPaste, "Texte copié"], [md.MdImage, "Images"], [md.MdAudiotrack, "Fichiers audio"], [md.MdTravelExplore, "Recherche web"]];
  for (let i = 0; i < src.length; i++) {
    const x = 6.3 + (i % 2) * 3.25, y = 1.5 + Math.floor(i / 2) * 1.0;
    card(s, "Type " + (i + 1), x, y, 3.1, 0.85);
    s.addImage({ objectName: src[i][1] + " icône", data: await icon(src[i][0], HEX.accent1), x: x + 0.18, y: y + 0.17, w: 0.5, h: 0.5 });
    s.addText(src[i][1], { x: x + 0.82, y, w: 2.2, h: 0.85, fontSize: 19, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addText([{ text: "Gratuit : jusqu'à 50 sources par carnet", options: { bold: true, breakLine: true } }, { text: "YouTube : vidéos publiques avec sous-titres" }], { x: 6.3, y: 5.6, w: 6.4, h: 0.9, fontSize: 18, color: C.text2, margin: 0, isTextBox: true });
  s.addNotes("Ensuite, on ajoute des sources. Les sources sont les documents que l'IA a le droit d'utiliser. Cliquez sur Add sources : cette fenêtre s'ouvre. Vous pouvez importer des PDF ou des fichiers Word, coller un lien de site web ou de vidéo YouTube, ajouter des Google Docs ou Slides depuis votre Drive, coller du texte, et même ajouter des images ou de l'audio. Vous pouvez aussi taper un sujet dans la barre de recherche : l'outil cherche sur le web et vous propose des sources. En version gratuite, on peut mettre jusqu'à 50 sources par carnet. Attention : les vidéos YouTube doivent être publiques et avoir des sous-titres.");

  // ===== 6. Chat =====
  s = content("Utilisation", "Poser des questions, avec citations", "video");
  await framed(s, SHOT("05_chat_with_citations"), 5.35, 1.6, 7.35, "Réponse avec citations");
  const chat = [["Poser sa question", "Dans la zone de chat"], ["Lire la réponse", "Basée sur vos sources"], ["Cliquer sur un numéro", "Voir le passage exact"], ["Enregistrer en note", "Bouton « Save to note »"]];
  chat.forEach((c, i) => {
    const y = 1.6 + i * 1.25;
    numCircle(s, i + 1, 0.6, y, 0.75, C.accent2, "Étape chat " + (i + 1));
    twoLine(s, c[0], c[1], 1.55, y - 0.15, 3.65, 1.05, 22, 18);
  });
  caption(s, "Les petits numéros gris = les citations", 5.35, 5.95, 7.35);
  s.addNotes("Voici la partie la plus importante : poser des questions. Tapez votre question dans la zone de chat, ou cliquez sur une question suggérée. La réponse est construite uniquement à partir de vos sources. Regardez les petits numéros dans la réponse : ce sont des citations. Si vous cliquez sur un numéro, l'outil vous montre le passage exact utilisé dans votre source. C'est comme ça qu'on vérifie que la réponse est juste. Si une réponse est utile, cliquez sur Save to note pour la garder dans votre carnet.");

  // ===== 7. Outils d'étude =====
  pres.addSection({ title: "Créations" });
  s = content("Créations", "Outils d'étude : rapports et guides", "video");
  await framed(s, SHOT("08_reports_menu"), 6.15, 1.75, 6.55, "Menu Créer un rapport");
  caption(s, "Studio → Reports → choisir un format", 6.15, 5.65, 6.55);
  const tools = [[md.MdSummarize, "Guide de la source", "Résumé de chaque source"], [md.MdArticle, "Document de synthèse", "Idées clés et citations"], [md.MdSchool, "Guide d'étude", "Quiz, sujets, glossaire"], [md.MdEdit, "Format libre", "Ex. : une FAQ"]];
  for (let i = 0; i < 4; i++) {
    const y = 1.6 + i * 1.25;
    await circleIcon(s, tools[i][0], 0.6, y, 0.8, C.accent1, tools[i][1]);
    twoLine(s, tools[i][1], tools[i][2], 1.6, y - 0.1, 4.3, 1.0, 22, 18);
  }
  s.addNotes("NotebookLM écrit aussi des documents d'étude pour vous. Chaque source a un guide, c'est-à-dire un court résumé. Dans le panneau Studio, cliquez sur Reports. Vous pouvez choisir un document de synthèse, appelé Briefing doc, avec les idées clés et des citations. Vous pouvez choisir un guide d'étude, Study guide, avec un petit quiz, des sujets de dissertation et un glossaire des mots importants. Avec Create your own, vous décrivez ce que vous voulez, par exemple une liste de questions fréquentes. L'outil propose aussi des formats adaptés à votre sujet.");

  // ===== 8. Audio =====
  s = content("Créations", "Aperçus audio : des podcasts IA", "both");
  await framed(s, SHOT("06_audio_overview_options"), 0.7, 1.6, 5.1, "Personnaliser l'aperçu audio");
  const fmts = [["Deep Dive", "2 voix discutent"], ["Brief", "1 voix, < 2 min"], ["Critique", "Avis d'expert"], ["Debate", "2 voix débattent"]];
  fmts.forEach((f, i) => {
    const x = 6.35 + (i % 2) * 3.2, y = 1.5 + Math.floor(i / 2) * 1.35;
    card(s, "Format " + f[0], x, y, 3.05, 1.2);
    s.addText([{ text: f[0], options: { bold: true, fontSize: 21, color: C.accent1, breakLine: true } }, { text: f[1], options: { fontSize: 18, color: C.text2 } }], { x: x + 0.22, y, w: 2.7, h: 1.2, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([
    { text: "Choisir la langue et la durée", options: { bullet: true, breakLine: true } },
    { text: "Dire sur quoi se concentrer", options: { bullet: true, breakLine: true } },
    { text: "Mode interactif : « Join » pour poser une question", options: { bullet: true } },
  ], { x: 6.35, y: 4.35, w: 6.35, h: 1.9, fontSize: 20, color: C.text1, paraSpaceAfter: 8, margin: 0, isTextBox: true });
  s.addNotes("Voici la fonction qui a rendu NotebookLM célèbre : les aperçus audio, ou Audio Overviews. Ils transforment vos sources en podcast. Il existe quatre formats. Deep Dive : deux voix IA discutent de vos documents. Brief : une seule voix donne l'essentiel en moins de deux minutes. Critique : un avis d'expert, par exemple sur votre exposé. Debate : deux voix défendent des points de vue différents. On choisit la langue, dont le français, et la durée, et on peut écrire sur quoi les animateurs doivent se concentrer. En mode interactif, on appuie sur Join pendant l'écoute pour poser une question, et ils répondent à partir de vos sources.");

  // ===== 9. Autres créations =====
  s = content("Créations", "Plus de créations dans le Studio", "both");
  const outs = [["10_video_overview_result", "Aperçu vidéo", "Juil. 2025"], ["11_slide_deck_example", "Diaporama", "Nov. 2025"], ["12_mind_map", "Carte mentale", "Mars 2025"], ["13_flashcards", "Fiches", "Sept. 2025"], ["14_quiz", "Quiz", "Sept. 2025"], ["15_infographic", "Infographie", "Nov. 2025"], ["16_data_table", "Tableau", "Déc. 2025"]];
  const tw = 2.9, th = 1.55, gx = 0.2;
  outs.forEach((o, i) => {
    const x = 0.6 + (i % 4) * (tw + gx), y = 1.45 + Math.floor(i / 4) * 2.7;
    card(s, o[1] + " vignette", x, y, tw, 2.5);
    s.addImage({ objectName: o[1], path: SHOT(o[0]), x: x + 0.1, y: y + 0.1, w: tw - 0.2, h: th, sizing: { type: "cover", w: tw - 0.2, h: th }, altText: o[1] });
    s.addText(o[1], { x: x + 0.15, y: y + 1.72, w: tw - 0.3, h: 0.42, fontSize: 21, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(o[2], { x: x + 0.15, y: y + 2.1, w: tw - 0.3, h: 0.32, fontSize: 15, color: C.accent1, bold: true, valign: "middle", margin: 0, isTextBox: true });
  });
  const lx = 0.6 + 3 * (tw + gx), ly = 1.45 + 2.7;
  card(s, "Mode d'emploi", lx, ly, tw, 2.5, C.accent1);
  s.addText([{ text: "Comment ?", options: { bold: true, breakLine: true } }, { text: "Cliquer, personnaliser, puis Generate" }], { x: lx + 0.25, y: ly + 0.2, w: tw - 0.5, h: 2.1, fontSize: 20, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Le Studio peut créer beaucoup d'autres choses. L'aperçu vidéo est une vidéo commentée avec des images. Le diaporama crée des diapositives. La carte mentale montre les idées principales sous forme de carte qu'on peut ouvrir et fermer. Les fiches aident à mémoriser le vocabulaire, et le quiz vous teste avec des questions à choix multiples. L'infographie résume les idées sur une seule image. Le tableau de données organise les informations de vos sources. La date sous chaque vignette indique quand Google a lancé la fonction. Pour les utiliser : on clique sur le bouton dans le Studio, on personnalise, puis on appuie sur Generate.");

  // ===== 10. Nouveautés 2026 (web) =====
  pres.addSection({ title: "Nouveautés" });
  s = content("Nouveautés", "Nouveautés 2026 (sources officielles)", "web");
  const news = [
    [md.MdDriveFileRenameOutline, "Juil. 2026", "Nouveau nom", "Gemini Notebook, aussi dans l'app Gemini"],
    [md.MdPsychology, "Juin 2026", "Recherche plus puissante", "Gemini 3.5 : exécute du code, cherche sur le web"],
    [md.MdCloudSync, "Mai 2026", "Synchro Drive", "Les fichiers Drive se mettent à jour seuls"],
    [md.MdClass, "Avr. 2026", "Google Classroom", "Carnets de cours (étudiants, 18+)"],
    [md.MdSlideshow, "Mars 2026", "Modifier et exporter", "Export PowerPoint, historique du chat"],
    [md.MdMovie, "Mars 2026", "Vidéos « Cinematic »", "Abonnés AI Ultra, 18+, en anglais"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + (i % 3) * 4.1, y = 1.45 + Math.floor(i / 3) * 2.6;
    card(s, "Nouveauté " + (i + 1), x, y, 3.9, 2.45);
    await circleIcon(s, news[i][0], x + 0.25, y + 0.22, 0.75, C.accent3, news[i][2]);
    s.addText(news[i][1], { x: x + 2.3, y: y + 0.35, w: 1.4, h: 0.48, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.24, fill: { color: C.text2 }, color: C.background1, fontSize: 15, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: news[i][2], options: { bold: true, fontSize: 21, color: C.text1, breakLine: true } }, { text: news[i][3], options: { fontSize: 17, color: C.text2 } }], { x: x + 0.25, y: y + 1.07, w: 3.45, h: 1.3, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 2 });
  }
  caption(s, "Dates d'annonce de Google. Liens sur la dernière diapositive.", 0.6, 6.55, 9);
  s.addNotes("Les vidéos peuvent vite devenir anciennes, donc nous avons vérifié les blogs et l'aide officielle de Google. En juillet 2026, NotebookLM a été renommé Gemini Notebook, et vos carnets sont aussi utilisables dans l'application Gemini. En juin 2026, la recherche est devenue plus puissante : l'outil fonctionne avec Gemini 3.5, peut écrire et exécuter du code pour analyser des données, et chercher lui-même des sources sur le web ; d'abord pour les abonnements payants. En mai, les fichiers Google Drive se mettent à jour automatiquement. En avril, les étudiants de 18 ans et plus ont eu des carnets de cours dans Google Classroom. En mars, on peut modifier les diapositives, les exporter en PowerPoint et garder l'historique du chat.");

  // ===== 11. Nouveautés vues dans la 2e vidéo =====
  s = content("Nouveautés", "Vu dans la 2e vidéo (octobre 2026)", "both");
  const v2 = [
    ["video2_01_configure_chat", "Configurer le chat", "Mode Learning Guide, rôle, longueur"],
    ["video2_03_deep_research", "Deep Research", "Trouve des sources pour vous"],
    ["video2_02_code_chart", "Code et graphiques", "Analyse un tableur, trace un graphique"],
    ["video2_04_action_items_table", "Export Sheets / PowerPoint", "Fichiers .xlsx et .pptx dans le Studio"],
  ];
  const vw = 5.95, vh = 2.55;
  v2.forEach((v, i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.45 + Math.floor(i / 2) * 2.75;
    card(s, v[1] + " carte", x, y, vw, vh);
    s.addImage({ objectName: v[1], path: SHOT(v[0]), x: x + 0.12, y: y + 0.12, w: 2.9, h: vh - 0.24, sizing: { type: "cover", w: 2.9, h: vh - 0.24 }, altText: v[1] });
    s.addText([{ text: v[1], options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } }, { text: v[2], options: { fontSize: 18, color: C.text2 } }], { x: x + 3.2, y: y + 0.15, w: 2.6, h: vh - 0.3, valign: "middle", margin: 0, isTextBox: true, paraSpaceAfter: 4 });
  });
  s.addNotes("La deuxième vidéo que nous avons regardée date d'octobre 2026 et montre plusieurs nouveautés. Un : Configurer le chat. On peut choisir le mode Learning Guide, idéal pour apprendre, donner un rôle à l'IA, par exemple « réponds comme un professeur », et choisir des réponses plus longues ou plus courtes. Deux : Deep Research. On décrit ce qu'on cherche et l'outil trouve lui-même des dizaines de sources sur le web. Trois : le code. À partir d'un tableur, il calcule et dessine un graphique. Quatre : l'export. On demande un tableau ou un résumé, et il crée un fichier Google Sheets ou PowerPoint qu'on peut télécharger. Ces fonctions sont confirmées par les pages officielles de Google.");

  // ===== 12. Exemple =====
  pres.addSection({ title: "En pratique" });
  s = content("En pratique", "Exemple : réviser une leçon", null);
  const ex = [[md.MdCreateNewFolder, "Créer", "Carnet « Photosynthèse »"], [md.MdUploadFile, "Ajouter", "Chapitre PDF, diapos du prof, 1 vidéo"], [md.MdChat, "Demander", "« Explique simplement », vérifier les citations"], [md.MdSchool, "Guide d'étude", "Mots clés et questions"], [md.MdHeadphones, "Écouter", "Podcast « Brief » dans le bus"], [md.MdQuiz, "Se tester", "Fiches et quiz la veille"]];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + (i % 3) * 4.1, y = 1.5 + Math.floor(i / 3) * 2.5;
    card(s, "Étape exemple " + (i + 1), x, y, 3.9, 2.3, i % 2 ? C.background2 : "E9E5FB");
    numCircle(s, i + 1, x + 0.25, y + 0.25, 0.6, C.accent1, "Numéro " + (i + 1));
    await circleIcon(s, ex[i][0], x + 2.95, y + 0.25, 0.7, C.accent2, ex[i][1]);
    s.addText([{ text: ex[i][1], options: { bold: true, fontSize: 23, color: C.text1, breakLine: true } }, { text: ex[i][2], options: { fontSize: 18, color: C.text2 } }], { x: x + 0.25, y: y + 1.0, w: 3.45, h: 1.2, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 2 });
  }
  caption(s, "Notre propre exemple, construit à partir des étapes des vidéos", 0.6, 6.5, 9);
  s.addNotes("Voici un exemple concret : un élève révise la leçon sur la photosynthèse. Étape un : créer un carnet appelé Photosynthèse. Étape deux : ajouter les sources, le chapitre du manuel en PDF, les diapositives du professeur et une bonne vidéo YouTube. Étape trois : poser une question, par exemple « Explique simplement la phase lumineuse », puis cliquer sur les citations pour vérifier. Étape quatre : créer un guide d'étude avec les mots clés et des questions d'entraînement. Étape cinq : générer un podcast court au format Brief et l'écouter dans le bus. Étape six : la veille du contrôle, utiliser les fiches et le quiz pour vérifier ce qu'on a retenu.");

  // ===== 13. Conseils =====
  s = content("En pratique", "Conseils et bonnes pratiques", null);
  const tips = [[md.MdVerifiedUser, "Sources fiables", "Bonnes sources = bonnes réponses"], [md.MdCenterFocusStrong, "Questions précises", "« Compare A et B »"], [md.MdChecklist, "Cocher l'utile", "Décocher les autres sources"], [md.MdTune, "Personnaliser", "Sujet, durée, langue"], [md.MdBookmarkAdd, "Garder en notes", "Votre fiche de révision"], [md.MdFactCheck, "Vérifier les citations", "Toujours cliquer dessus"]];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 1.65;
    await circleIcon(s, tips[i][0], x, y, 1.0, [C.accent1, C.accent2][i % 2], tips[i][1]);
    twoLine(s, tips[i][1], tips[i][2], x + 1.25, y - 0.1, 4.7, 1.2, 24, 20);
  }
  s.addNotes("Voici nos meilleurs conseils. Un : utilisez des sources fiables, car l'IA n'est bonne que si vos documents sont bons. Deux : posez des questions précises ; « Compare A et B » donne une meilleure réponse que « Parle-moi de A ». Trois : dans le panneau Sources, décochez les documents inutiles pour que la réponse se concentre sur les bons. Quatre : avant d'appuyer sur Generate, personnalisez : le sujet, la durée, la langue. Cinq : enregistrez les bonnes réponses en notes, cela fait une fiche de révision. Et six, le plus important : cliquez toujours sur les citations pour vérifier.");

  // ===== 14. Limites =====
  s = content("En pratique", "Limites : faire attention", "web");
  const cols = [
    ["Ce qu'il ne fait pas", C.accent4, md.MdWarningAmber, ["Il peut se tromper", "Il ne connaît que vos sources", "Pas de sites payants", "Version gratuite limitée", "Certaines options : payant ou 18+"]],
    ["Vie privée", C.accent2, md.MdLock, ["Compte perso : pas d'entraînement de l'IA (sauf avis envoyé)", "Compte scolaire : protection renforcée", "Pas de données personnelles", "Respecter les règles de l'école"]],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 6.15, y = 1.45;
    card(s, cols[i][0] + " carte", x, y, 5.95, 4.35);
    await circleIcon(s, cols[i][2], x + 0.3, y + 0.25, 0.75, cols[i][1], cols[i][0]);
    s.addText(cols[i][0], { x: x + 1.25, y: y + 0.25, w: 4.5, h: 0.75, fontSize: 24, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(cols[i][3].map((t, j, a) => ({ text: t, options: { bullet: true, breakLine: j < a.length - 1 } })), { x: x + 0.3, y: y + 1.2, w: 5.4, h: 3.0, fontSize: 22, color: C.text1, paraSpaceAfter: 12, valign: "top", margin: 0, isTextBox: true });
  }
  s.addText("« Gemini Notebook peut se tromper, vérifiez ses réponses. » (message de Google)", { x: 0.6, y: 6.0, w: 12.1, h: 0.6, fontSize: 19, italic: true, bold: true, color: C.accent1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Parlons des limites. NotebookLM est utile, mais pas parfait. Il peut se tromper : Google l'écrit lui-même sous chaque chat, il faut vérifier les réponses. Il ne connaît que vos sources : si vos sources sont fausses, les réponses le seront aussi. Il ne peut pas lire les sites payants, et les vidéos YouTube doivent être publiques avec sous-titres. La version gratuite a des limites, par exemple 50 sources par carnet et des limites par jour. Certaines nouveautés sont réservées aux abonnements payants ou aux plus de 18 ans. Pour la vie privée : avec un compte personnel, Google dit que vos contenus ne servent pas à entraîner ses modèles, sauf si vous envoyez un avis. Les comptes scolaires sont encore mieux protégés. Mais ne mettez jamais d'informations personnelles et respectez les règles de votre école.");

  // ===== 15. À retenir =====
  pres.addSection({ title: "Conclusion" });
  s = pres.addSlide({ masterName: "Dark", sectionTitle: "Conclusion" });
  s.addText("À retenir", { x: 0.7, y: 0.55, w: 11.9, h: 1.0, fontFace: THEME.headFontFace, fontSize: 44, bold: true, color: C.background1, margin: 0, isTextBox: true });
  const tk = [["Vos sources, votre expert", "L'IA répond à partir de vos documents"], ["Vérifiez les citations", "Chaque réponse montre sa source"], ["Apprendre autrement", "Podcasts, vidéos, cartes, quiz"], ["Un partenaire, pas un raccourci", "Comprendre, puis réfléchir soi-même"]];
  tk.forEach((t, i) => {
    const x = 0.7 + (i % 2) * 6.15, y = 1.9 + Math.floor(i / 2) * 1.95;
    numCircle(s, i + 1, x, y, 0.9, [C.accent1, C.accent2, C.accent3, C.accent4][i], "À retenir " + (i + 1));
    s.addText([{ text: t[0], options: { bold: true, fontSize: 25, color: "FFFFFF", breakLine: true } }, { text: t[1], options: { fontSize: 20, color: "D8D4F5" } }], { x: x + 1.15, y: y - 0.25, w: 4.85, h: 1.4, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([{ text: "Essayez dès aujourd'hui :  ", options: { color: "D8D4F5" } }, { text: "notebook.google.com", options: { bold: true, color: "FFFFFF" } }], { x: 0.7, y: 6.05, w: 11.9, h: 0.7, fontSize: 26, margin: 0, isTextBox: true });
  s.addNotes("Pour terminer, voici quatre choses à retenir. Un : NotebookLM, maintenant Gemini Notebook, devient un expert des sources que vous lui donnez. Deux : chaque réponse a des citations, vérifiez-les toujours. Trois : on peut apprendre de plusieurs façons : podcasts, vidéos, cartes mentales, fiches, quiz et diapositives. Quatre : c'est un partenaire d'étude, pas un raccourci. Utilisez-le pour comprendre plus vite, mais réfléchissez et écrivez vous-mêmes. Vous pouvez l'essayer gratuitement dès aujourd'hui sur notebook.google.com. Merci ! Avez-vous des questions ?");

  // ===== 16. Sources =====
  s = content("Conclusion", "Sources", null);
  const L = [
    ["Vidéo 1 : « Master Gemini Notebook in 11 Minutes »", "https://youtu.be/ETBy8riF4Lo"],
    ["Vidéo 2 : « The Only NotebookLM Guide You'll Ever Need »", null],
    ["NotebookLM devient Gemini Notebook (juil. 2026)", "https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/"],
    ["Recherche avancée, Gemini 3.5 (juin 2026)", "https://blog.google/innovation-and-ai/products/notebooklm/better-research-notebooklm/"],
    ["Synchronisation Drive (mai 2026)", "https://workspaceupdates.googleblog.com/2026/05/keep-your-sources-up-to-date-with-automatic-Drive-syncing-in-NotebookLM.html"],
    ["Carnets Google Classroom (avr. 2026)", "https://workspaceupdates.googleblog.com/2026/04/students-can-now-create-personal-class-notebooks-with-NotebookLM-in-Google-Classroom.html"],
    ["Personnalisation, export PPTX (mars 2026)", "https://workspaceupdates.googleblog.com/2026/03/new-ways-to-customize-and-interact-with-your-content-in-NotebookLM.html"],
    ["Vidéos Cinematic (mars 2026)", "https://blog.google/innovation-and-ai/products/notebooklm/generate-your-own-cinematic-video-overviews-in-notebooklm/"],
    ["Tableaux de données (déc. 2025)", "https://workspaceupdates.googleblog.com/2025/12/transform-sources-structured-data-tables-notebooklm.html"],
    ["Diaporamas et infographies (nov. 2025)", "https://workspaceupdates.googleblog.com/2025/11/workspace-nano-banana-pro.html"],
    ["Deep Research (nov. 2025)", "https://blog.google/technology/google-labs/notebooklm-deep-research-file-types/"],
    ["Fiches, quiz, rapports (sept. 2025)", "https://workspaceupdates.googleblog.com/2025/09/flashcards-quizzes-reports-notebook-lm-google-education.html"],
    ["Aperçus vidéo (juil. 2025)", "https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-video-overviews-studio-upgrades/"],
    ["Cartes mentales (mars 2025)", "https://workspaceupdates.googleblog.com/2025/03/new-features-available-in-notebooklm.html"],
    ["Objectifs de chat personnalisés", "https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-custom-personas-engine-upgrade/"],
    ["Aide : utiliser le chat", "https://support.google.com/notebooklm/answer/16179559"],
    ["Aide : ajouter des sources", "https://support.google.com/notebooklm/answer/16215270"],
    ["Aide : offres et limites", "https://support.google.com/notebooklm/answer/16213268"],
    ["Aide : aperçus audio", "https://support.google.com/notebooklm/answer/16212820"],
    ["Aide : confidentialité", "https://support.google.com/notebooklm/answer/17004255"],
  ];
  const short = (u) => { const m = u.replace(/^https:\/\//, "").split("/").filter(Boolean); return m.length > 2 ? m[0] + "/…/" + m[m.length - 1].replace(/\.html$/, "") : m.join("/"); };
  [L.slice(0, 10), L.slice(10)].forEach((col, ci) => {
    const runs = [];
    col.forEach((it, j) => {
      const last = j === col.length - 1;
      runs.push({ text: it[0], options: { bold: true, color: C.text1, breakLine: true } });
      runs.push(it[1] ? { text: short(it[1]), options: { color: C.accent1, fontSize: 11, hyperlink: { url: it[1] }, breakLine: !last } } : { text: "Vidéo fournie par le groupe (YouTube)", options: { color: C.accent6, fontSize: 11, breakLine: !last } });
    });
    s.addText(runs, { x: 0.6 + ci * 6.15, y: 1.4, w: 5.95, h: 5.45, fontSize: 13, valign: "top", paraSpaceAfter: 2, margin: 0, isTextBox: true });
  });
  s.addNotes("Cette diapositive liste toutes nos sources. Les deux premières sont les vidéos YouTube que nous avons regardées, qui montrent l'outil étape par étape. Les autres sont des pages officielles de Google : le blog Google, le blog Google Workspace Updates et le centre d'aide. Nous les avons utilisées pour vérifier les nouveautés et leurs dates, les limites de la version gratuite et les règles de confidentialité. Si vous voulez en savoir plus, ces liens sont un bon point de départ.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
