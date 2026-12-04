// Builds NotebookLM_Presentation.pptx
// Run: NODE_PATH=<dir with pptxgenjs, react-icons, react, react-dom, sharp>/node_modules node build_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const md = require("react-icons/md");
const { applyTheme } = require(process.env.APPLY_THEME);

const DIR = __dirname;
const SHOT = (n) => path.join(DIR, "screenshots", "video_" + n + ".png");
const OUT = path.join(DIR, "NotebookLM_Presentation.pptx");

const THEME = {
  name: "Notebook Violet",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C1A33", lt1: "FFFFFF", dk2: "2B2570", lt2: "F2F0FA",
    accent1: "5B3FD6", accent2: "0E8F86", accent3: "E8962A", accent4: "D9485F",
    accent5: "3478D6", accent6: "6E6A8A", hlink: "5B3FD6", folHlink: "2B2570",
  },
};
const HEX = THEME.colors;

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
async function imgSize(p) { const m = await sharp(p).metadata(); return { w: m.width, h: m.height }; }

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "NotebookLM: Your AI Research Assistant";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  // ---------- Layouts ----------
  pres.defineSlideMaster({
    title: "Dark", background: { color: HEX.dk1 },
    objects: [],
  });
  pres.defineSlideMaster({
    title: "Content", background: { color: HEX.lt1 },
    margin: [0.5, 0.6, 0.5, 0.6],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 9.6, h: 0.9, fontSize: 34, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 }, text: "" } },
      { text: { text: "NotebookLM  ·  now Gemini Notebook", options: { x: 0.6, y: 7.0, w: 5, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.55, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
  });

  // ---------- Helpers ----------
  const TAGS = {
    video: { text: "From the video", fill: C.accent2 },
    web: { text: "From web research", fill: C.accent3 },
    both: { text: "Video + web research", fill: C.accent1 },
  };
  function tag(s, kind) {
    const t = TAGS[kind];
    s.addText(t.text, { objectName: "Source tag", x: 10.45, y: 0.55, w: 2.3, h: 0.42, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.21, fill: { color: t.fill }, color: C.background1, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  }
  async function framed(s, file, x, y, w, name, maxH) {
    const sz = await imgSize(file);
    let h = (w * sz.h) / sz.w;
    if (maxH && h > maxH) { h = maxH; w = (h * sz.w) / sz.h; }
    const pad = 0.08;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: name + " frame", x: x - pad, y: y - pad, w: w + 2 * pad, h: h + 2 * pad, rectRadius: 0.1, fill: { color: C.background1 }, line: { color: C.background2, width: 1 }, shadow: { type: "outer", color: "2B2570", opacity: 0.18, blur: 10, offset: 3, angle: 90 } });
    s.addImage({ objectName: name, path: file, x, y, w, h, altText: name });
    return { x, y, w, h };
  }
  async function circleIcon(s, Comp, x, y, d, fill, name) {
    s.addShape(pres.shapes.OVAL, { objectName: name + " circle", x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
    const pad = d * 0.22;
    s.addImage({ objectName: name + " icon", data: await icon(Comp, "FFFFFF"), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad });
  }
  function numCircle(s, n, x, y, d, fill, name) {
    s.addText(String(n), { objectName: name, x, y, w: d, h: d, shape: pres.shapes.OVAL, fill: { color: fill }, color: C.background1, fontSize: Math.round(d * 30), bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  }
  function content(section, title, kind) {
    const s = pres.addSlide({ masterName: "Content", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    if (kind) tag(s, kind);
    return s;
  }

  // ================= 1. Title =================
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "Dark", sectionTitle: "Introduction" });
  s.addText("AI TOOLS  ·  GROUP PRESENTATION", { x: 0.7, y: 1.2, w: 6, h: 0.4, fontSize: 14, bold: true, color: C.accent3, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("NotebookLM: Your AI Research Assistant", { x: 0.7, y: 1.75, w: 6.1, h: 2.1, fontFace: THEME.headFontFace, fontSize: 42, bold: true, color: C.background1, valign: "top", margin: 0, isTextBox: true });
  s.addText("Now called Gemini Notebook. A beginner's guide for students and teachers", { x: 0.7, y: 3.95, w: 5.9, h: 0.9, fontSize: 20, color: "CFCBF2", margin: 0, isTextBox: true });
  s.addText([{ text: "Presented by", options: { bold: true, color: "FFFFFF", breakLine: true } }, { text: "Omari Mohammed   ·   Mchimcha Anass", options: { color: "CFCBF2", breakLine: true } }, { text: "Faquihi Soumaya   ·   Amine Wissal", options: { color: "CFCBF2", breakLine: true } }, { text: "Sabri Ihsane   ·   Fatima-ezzahrae Mouiti", options: { color: "CFCBF2" } }], { x: 0.7, y: 5.0, w: 6.2, h: 1.75, fontSize: 18, paraSpaceAfter: 2, margin: 0, isTextBox: true });
  await framed(s, SHOT("01_landing_page"), 7.25, 1.75, 5.45, "Gemini Notebook landing page");
  s.addText("The Gemini Notebook home page (screenshot from the video)", { x: 7.25, y: 4.95, w: 5.45, h: 0.3, fontSize: 11, color: "A9A4D6", margin: 0, isTextBox: true });
  s.addNotes("Hello everyone. Today our group will show you NotebookLM, a free AI tool from Google. In July 2026 Google renamed it Gemini Notebook, so if you search for it, you will see both names. It is the same tool. NotebookLM is like a research assistant: you give it your own documents, and it helps you understand them. We will show you how to start, what it can make for you, the newest features, a real study example, and its limits. By the end, you should be able to use it for your next lesson or assignment.");

  // ================= 2. What is it =================
  s = content("Introduction", "What is NotebookLM?", "both");
  s.addText("An AI notebook that reads the sources you give it and answers from them, with citations.", { x: 0.6, y: 1.5, w: 6.2, h: 1.3, fontSize: 24, bold: true, color: C.accent1, valign: "top", margin: 0, isTextBox: true });
  const what = [
    [md.MdBusiness, "Made by Google", "Built by Google Labs and powered by Google's Gemini AI models"],
    [md.MdDriveFileRenameOutline, "New name: Gemini Notebook", "Renamed in July 2026. Same tool, new site: notebook.google.com"],
    [md.MdMoneyOff, "Free to start", "Free with any Google account. Paid Google AI plans raise the limits"],
  ];
  for (let i = 0; i < what.length; i++) {
    const y = 3.05 + i * 1.2;
    await circleIcon(s, what[i][0], 0.6, y, 0.8, [C.accent1, C.accent2, C.accent3][i], what[i][1]);
    s.addText([{ text: what[i][1], options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } }, { text: what[i][2], options: { fontSize: 15, color: C.accent6 } }], { x: 1.65, y: y - 0.1, w: 5.2, h: 1.0, valign: "middle", margin: 0, isTextBox: true });
  }
  await framed(s, SHOT("02_my_notebooks"), 7.3, 1.6, 5.4, "My notebooks page");
  s.addText("Your notebooks: one per topic or project", { x: 7.3, y: 4.8, w: 5.4, h: 0.3, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("So what is it? NotebookLM is an AI notebook. You upload your own sources, like a textbook chapter, a web page or a YouTube video, and the AI reads them. When you ask a question, it answers from your sources and shows you exactly where each idea comes from. It was made by Google Labs and runs on Google's Gemini models. In July 2026 Google renamed it Gemini Notebook, and the new address is notebook.google.com. It is free with a normal Google account. Paid Google AI plans give higher limits, for example more sources per notebook. On the right you can see the home page with a notebook for each topic.");

  // ================= 3. Why =================
  s = content("Introduction", "Why use it?", null);
  const why = [
    [md.MdMenuBook, "Too much to read?", "Get quick summaries and a guide to each source"],
    [md.MdVerified, "Can't trust AI answers?", "Every answer points to the exact place in your sources"],
    [md.MdQuiz, "Revision takes ages?", "Make flashcards, quizzes and study guides in one click"],
    [md.MdSchool, "Teachers short on time?", "Turn lesson materials into slides, reports and quizzes"],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.65;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "Why card " + (i + 1), x, y, w: 5.95, h: 2.35, rectRadius: 0.15, fill: { color: C.background2 }, line: { color: C.background2 } });
    await circleIcon(s, why[i][0], x + 0.4, y + 0.45, 1.0, [C.accent1, C.accent2, C.accent3, C.accent4][i], why[i][1]);
    s.addText([{ text: why[i][1], options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } }, { text: why[i][2], options: { fontSize: 17, color: C.text2 } }], { x: x + 1.7, y: y + 0.3, w: 3.95, h: 1.75, valign: "middle", margin: 0, isTextBox: true, paraSpaceAfter: 6 });
  }
  s.addNotes("Why should students and teachers use it? First, we all have too much to read. NotebookLM gives you a short summary and a guide for every source. Second, many people don't trust AI because it can invent things. Here, every answer has small numbers that link to the exact sentence in your sources, so you can check. Third, revising takes a lot of time. With one click it makes flashcards, quizzes and study guides from your own notes. And for teachers, it can turn lesson materials into slides, reports and quiz questions, which saves preparation time.");

  // ================= 4. Getting started =================
  pres.addSection({ title: "How to use it" });
  s = content("How to use it", "Getting started in 4 steps", "both");
  const steps = [
    ["Go to the site", "notebook.google.com (old link notebooklm.google.com still works)"],
    ["Sign in", "Use your Google or school account"],
    ["Create a notebook", "Click  + Create new"],
    ["Meet the 3 panels", "Sources (left), Chat (middle), Studio (right)"],
  ];
  steps.forEach((st, i) => {
    const y = 1.55 + i * 1.3;
    numCircle(s, i + 1, 0.6, y, 0.7, C.accent1, "Step " + (i + 1));
    s.addText([{ text: st[0], options: { bold: true, fontSize: 19, color: C.text1, breakLine: true } }, { text: st[1], options: { fontSize: 15, color: C.accent6 } }], { x: 1.5, y: y - 0.15, w: 3.6, h: 1.05, valign: "middle", margin: 0, isTextBox: true });
  });
  await framed(s, SHOT("03_new_notebook_three_panels"), 5.45, 1.6, 7.25, "New empty notebook");
  const labs = [["Sources", 5.45 + 0.2], ["Chat", 5.45 + 3.0], ["Studio", 5.45 + 5.75]];
  labs.forEach(([t, x]) => s.addText(t, { x, y: 5.85, w: 1.3, h: 0.4, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.2, fill: { color: C.accent1 }, color: C.background1, fontSize: 13, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true }));
  s.addNotes("Let's get started. Step one: go to notebook.google.com. If you use the old address, notebooklm.google.com, it will send you to the new site. Step two: sign in with your Google account or your school account. Step three: click Create new. Step four: you will see an empty notebook with three panels. On the left is Sources, where you put your documents. In the middle is Chat, where you ask questions. On the right is Studio, where you create things like podcasts, quizzes and mind maps. This screenshot is from the video we watched.");

  // ================= 5. Sources =================
  s = content("How to use it", "Adding sources", "both");
  await framed(s, SHOT("04_add_sources_dialog"), 0.7, 1.6, 5.3, "Add sources dialog");
  s.addText("Click  + Add sources  to open this window", { x: 0.7, y: 5.95, w: 5.3, h: 0.3, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true });
  const src = [
    [md.MdPictureAsPdf, "PDFs & Word files"], [md.MdLanguage, "Websites"],
    [md.MdOndemandVideo, "YouTube links"], [md.MdDescription, "Google Docs, Slides, Sheets"],
    [md.MdContentPaste, "Copied text"], [md.MdImage, "Images"],
    [md.MdAudiotrack, "Audio files"], [md.MdTravelExplore, "Search the web for sources"],
  ];
  for (let i = 0; i < src.length; i++) {
    const x = 6.65 + (i % 2) * 3.1, y = 1.55 + Math.floor(i / 2) * 0.98;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "Source chip " + (i + 1), x, y, w: 2.95, h: 0.8, rectRadius: 0.12, fill: { color: C.background2 }, line: { color: C.background2 } });
    s.addImage({ objectName: src[i][1] + " icon", data: await icon(src[i][0], HEX.accent1), x: x + 0.18, y: y + 0.18, w: 0.44, h: 0.44 });
    s.addText(src[i][1], { x: x + 0.75, y, w: 2.1, h: 0.8, fontSize: 15, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addText([{ text: "Free plan: up to 50 sources per notebook", options: { bold: true, breakLine: true } }, { text: "YouTube: public videos with captions only" }], { x: 6.65, y: 5.6, w: 6.05, h: 0.75, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });
  s.addNotes("Next, you add sources. Sources are the materials the AI is allowed to use. Click Add sources and this window opens. You can upload files like PDFs and Word documents, paste a website or a YouTube link, add files from Google Drive like Docs, Slides and Sheets, paste copied text, or even add images and audio. You can also type a topic in the search box and the tool will search the web and suggest sources for you. On the free plan you can add up to 50 sources in one notebook. One small warning: YouTube videos must be public and have captions.");

  // ================= 6. Chat =================
  s = content("How to use it", "Ask questions, get answers with citations", "video");
  await framed(s, SHOT("05_chat_with_citations"), 5.0, 1.6, 7.7, "Chat answer with citations");
  const chat = [
    ["Ask in the chat box", "Use your own words, or click a suggested question"],
    ["Read the answer", "It is built only from your sources"],
    ["Click a number", "It shows the exact passage in the source"],
    ["Save to note", "Keep the best answers for later"],
  ];
  chat.forEach((c, i) => {
    const y = 1.55 + i * 1.2;
    numCircle(s, i + 1, 0.6, y, 0.65, C.accent2, "Chat step " + (i + 1));
    s.addText([{ text: c[0], options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } }, { text: c[1], options: { fontSize: 14, color: C.accent6 } }], { x: 1.45, y: y - 0.15, w: 3.3, h: 0.95, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText("The small grey numbers in the answer are citations", { x: 5.0, y: 6.05, w: 7.7, h: 0.3, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("Now the most important part: asking questions. Type your question in the chat box at the bottom, or click one of the suggested questions. The answer is built from your sources. Look at the small numbers in the answer. These are citations. If you click a number, the tool shows you the exact passage it used from your source. This is how you check that the answer is correct. If an answer is useful, click Save to note, and it will be kept in your notebook for later. In the video, the speaker asks about index funds and gets a detailed answer with citations.");

  // ================= 7. Study tools =================
  pres.addSection({ title: "What it can create" });
  s = content("What it can create", "Study tools: reports, guides and notes", "video");
  await framed(s, SHOT("08_reports_menu"), 6.0, 1.7, 6.7, "Create report menu");
  const tools = [
    [md.MdSummarize, "Source guide", "A short summary of each source"],
    [md.MdArticle, "Briefing doc", "Key insights and quotes"],
    [md.MdSchool, "Study guide", "Short quiz, essay questions, glossary"],
    [md.MdEdit, "Create your own", "e.g. ask for an FAQ in your style"],
  ];
  for (let i = 0; i < tools.length; i++) {
    const y = 1.55 + i * 1.2;
    await circleIcon(s, tools[i][0], 0.6, y, 0.7, C.accent1, tools[i][1]);
    s.addText([{ text: tools[i][1], options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } }, { text: tools[i][2], options: { fontSize: 15, color: C.accent6 } }], { x: 1.5, y: y - 0.12, w: 4.2, h: 0.95, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addText("Studio  →  Reports  →  choose a format", { x: 6.0, y: 5.7, w: 6.7, h: 0.3, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("NotebookLM also writes study documents for you. Every source gets a Source guide, which is a short summary. In the Studio panel, click Reports. You can choose a Briefing doc, which gives the key ideas and quotes. You can choose a Study guide, which has a short quiz, essay questions and a glossary of key words. There is also a Blog post format. And with Create your own, you describe what you want, for example a list of frequently asked questions. The tool also suggests formats based on your topic.");

  // ================= 8. Audio =================
  s = content("What it can create", "Audio Overviews: AI podcasts", "both");
  await framed(s, SHOT("06_audio_overview_options"), 0.7, 1.6, 5.35, "Customise Audio Overview");
  const fmts = [["Deep Dive", "Two hosts discuss your sources (default)"], ["Brief", "One speaker, key points in under 2 minutes"], ["Critique", "Expert feedback on your work"], ["Debate", "Two hosts argue different sides"]];
  fmts.forEach((f, i) => {
    const x = 6.55 + (i % 2) * 3.1, y = 1.55 + Math.floor(i / 2) * 1.3;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "Format " + f[0], x, y, w: 2.95, h: 1.15, rectRadius: 0.12, fill: { color: C.background2 }, line: { color: C.background2 } });
    s.addText([{ text: f[0], options: { bold: true, fontSize: 17, color: C.accent1, breakLine: true } }, { text: f[1], options: { fontSize: 13, color: C.text2 } }], { x: x + 0.2, y, w: 2.6, h: 1.15, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([
    { text: "Pick the language and length", options: { bullet: true, breakLine: true } },
    { text: "Tell the hosts what to focus on", options: { bullet: true, breakLine: true } },
    { text: "Interactive mode: press Join and ask the hosts a question", options: { bullet: true } },
  ], { x: 6.55, y: 4.3, w: 6.1, h: 1.6, fontSize: 16, color: C.text1, paraSpaceAfter: 6, margin: 0, isTextBox: true });
  s.addNotes("This is the feature that made NotebookLM famous: Audio Overviews. It turns your sources into a podcast. Click Audio Overview in Studio, then the pencil icon to customise. There are four formats. Deep Dive is a conversation between two AI hosts. Brief is one speaker giving the key points in under two minutes. Critique gives expert feedback, for example on your essay. Debate has two hosts arguing different sides. You can choose the language and the length, and type what the hosts should focus on. In Interactive mode, you press Join while listening and ask the hosts a question, and they answer using your sources. It is great for revising on the bus.");

  // ================= 9. Other outputs =================
  s = content("What it can create", "More outputs in the Studio panel", "both");
  const outs = [
    ["10_video_overview_result", "Video Overview", "Jul 2025"],
    ["11_slide_deck_example", "Slide Deck", "Nov 2025"],
    ["12_mind_map", "Mind Map", "Mar 2025"],
    ["13_flashcards", "Flashcards", "Sep 2025"],
    ["14_quiz", "Quiz", "Sep 2025"],
    ["15_infographic", "Infographic", "Nov 2025"],
    ["16_data_table", "Data Table", "Dec 2025"],
  ];
  const tw = 2.9, th = 1.65, gx = 0.2;
  outs.forEach((o, i) => {
    const x = 0.6 + (i % 4) * (tw + gx), y = 1.5 + Math.floor(i / 4) * 2.65;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: o[1] + " tile", x, y, w: tw, h: 2.45, rectRadius: 0.12, fill: { color: C.background2 }, line: { color: C.background2 } });
    s.addImage({ objectName: o[1], path: SHOT(o[0]), x: x + 0.1, y: y + 0.1, w: tw - 0.2, h: th, sizing: { type: "cover", w: tw - 0.2, h: th }, altText: o[1] });
    s.addText(o[1], { x: x + 0.15, y: y + 1.82, w: 1.65, h: 0.5, fontSize: 15, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(o[2], { x: x + 1.85, y: y + 1.88, w: 0.92, h: 0.38, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.19, fill: { color: C.accent1 }, color: C.background1, fontSize: 11, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  const lx = 0.6 + 3 * (tw + gx), ly = 1.5 + 2.65;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "How-to tile", x: lx, y: ly, w: tw, h: 2.45, rectRadius: 0.12, fill: { color: C.accent1 }, line: { color: C.accent1 } });
  s.addText([{ text: "How:", options: { bold: true, breakLine: true } }, { text: "Click a Studio button, customise, then Generate" }], { x: lx + 0.25, y: ly + 0.2, w: tw - 0.5, h: 2.05, fontSize: 16, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Studio can create many other things. A Video Overview is a narrated video with pictures about your topic. A Slide Deck makes presentation slides. A Mind Map shows the main ideas as a map you can open and close. Flashcards help you memorise key words, and a Quiz tests you with multiple-choice questions. An Infographic puts the key ideas on one visual page. A Data Table organises information from your sources into a table. The date on each tile is when Google launched it. To use any of them, click the button in Studio, customise if you want, and press Generate. All these pictures are from the video.");

  // ================= 10. New features =================
  pres.addSection({ title: "Latest updates" });
  s = content("Latest updates", "New features & latest updates (2026)", "web");
  const news = [
    [md.MdDriveFileRenameOutline, "Jul 2026", "Renamed Gemini Notebook", "Also works inside the Gemini app and Google Search"],
    [md.MdPsychology, "Jun 2026", "Smarter research", "Gemini 3.5 can run code and find web sources itself (paid plans first)"],
    [md.MdCloudSync, "May 2026", "Drive auto-sync", "Sources from Google Drive update automatically"],
    [md.MdClass, "Apr 2026", "Google Classroom", "University students (18+) can make class notebooks"],
    [md.MdSlideshow, "Mar 2026", "Edit & export", "Revise slides, export to PowerPoint, chat history saved"],
    [md.MdMovie, "Mar 2026", "Cinematic videos", "Story-style Video Overviews (AI Ultra, 18+, English)"],
  ];
  for (let i = 0; i < news.length; i++) {
    const x = 0.6 + (i % 3) * 4.1, y = 1.5 + Math.floor(i / 3) * 2.6;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "News card " + (i + 1), x, y, w: 3.9, h: 2.4, rectRadius: 0.15, fill: { color: C.background2 }, line: { color: C.background2 } });
    await circleIcon(s, news[i][0], x + 0.25, y + 0.25, 0.7, C.accent3, news[i][2]);
    s.addText(news[i][1], { x: x + 2.55, y: y + 0.38, w: 1.1, h: 0.42, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.21, fill: { color: C.text2 }, color: C.background1, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: news[i][2], options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } }, { text: news[i][3], options: { fontSize: 14, color: C.text2 } }], { x: x + 0.25, y: y + 1.05, w: 3.4, h: 1.2, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 4 });
  }
  s.addText("Dates are Google's announcement dates. All sources are on the last slide.", { x: 0.6, y: 6.6, w: 9, h: 0.3, fontSize: 11, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("The video may already be a bit old, so we checked Google's official blogs and help pages for the newest updates. In July 2026, NotebookLM was renamed Gemini Notebook, and your notebooks can now also be used inside the Gemini app and Google Search. In June 2026, it got smarter research: it now runs on Gemini 3.5, can write and run code to analyse data, and can find web sources by itself. This started on paid plans first. In May, files from Google Drive started updating automatically. In April, university students aged 18 and over got class notebooks in Google Classroom. In March, you could edit slides, export them to PowerPoint and keep your chat history, and Cinematic Video Overviews arrived for Google AI Ultra users.");

  // ================= 11. Example =================
  pres.addSection({ title: "In practice" });
  s = content("In practice", "Example: studying one lesson", null);
  const ex = [
    [md.MdCreateNewFolder, "Create", "New notebook called \"Photosynthesis\""],
    [md.MdUploadFile, "Add sources", "Textbook chapter PDF, teacher's slides, one YouTube lesson"],
    [md.MdChat, "Ask", "\"Explain the light reactions simply.\" Then click the citations"],
    [md.MdSchool, "Study guide", "Reports → Study guide for key terms and questions"],
    [md.MdHeadphones, "Listen", "Audio Overview, Brief format, on the way to school"],
    [md.MdQuiz, "Test yourself", "Flashcards and a Quiz the night before the test"],
  ];
  const ew = 1.9, eg = 0.15;
  for (let i = 0; i < ex.length; i++) {
    const x = 0.6 + i * (ew + eg), y = 1.7;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "Example step " + (i + 1), x, y, w: ew, h: 4.3, rectRadius: 0.15, fill: { color: i % 2 ? C.background2 : "E9E5FB" }, line: { color: C.background2 } });
    numCircle(s, i + 1, x + 0.2, y + 0.2, 0.5, C.accent1, "Example number " + (i + 1));
    await circleIcon(s, ex[i][0], x + (ew - 0.9) / 2, y + 0.95, 0.9, C.accent2, ex[i][1]);
    s.addText(ex[i][1], { x: x + 0.12, y: y + 2.0, w: ew - 0.24, h: 0.5, fontSize: 17, bold: true, color: C.text1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(ex[i][2], { x: x + 0.15, y: y + 2.5, w: ew - 0.3, h: 1.6, fontSize: 14, color: C.text2, align: "center", valign: "top", margin: 0, isTextBox: true });
  }
  s.addText("Topic: Photosynthesis. Our own example, built from the steps shown in the video", { x: 0.6, y: 6.25, w: 9, h: 0.3, fontSize: 12, color: C.accent6, margin: 0, isTextBox: true });
  s.addNotes("Here is a real example of how a student could study one lesson, photosynthesis. Step one: create a new notebook called Photosynthesis. Step two: add your sources: the textbook chapter as a PDF, your teacher's slides, and one good YouTube lesson. Step three: ask a question like 'Explain the light reactions simply', and click the citation numbers to check the answer. Step four: open Reports and make a Study guide with key terms and practice questions. Step five: create a short Audio Overview in the Brief format and listen on the way to school. Step six: the night before the test, use Flashcards and a Quiz to check what you remember.");

  // ================= 12. Tips =================
  s = content("In practice", "Tips & best practices", null);
  const tips = [
    [md.MdVerifiedUser, "Use trusted sources", "Good sources in means good answers out"],
    [md.MdCenterFocusStrong, "Ask specific questions", "\"Compare A and B\" works better than \"Tell me about A\""],
    [md.MdChecklist, "Tick only what you need", "Untick sources to focus the answer"],
    [md.MdTune, "Customise outputs", "Set the focus, length and language before you press Generate"],
    [md.MdBookmarkAdd, "Save answers as notes", "Build your own revision sheet"],
    [md.MdFactCheck, "Always click the citations", "Check that the source really says it"],
  ];
  for (let i = 0; i < tips.length; i++) {
    const x = 0.6 + (i % 2) * 6.15, y = 1.6 + Math.floor(i / 2) * 1.6;
    await circleIcon(s, tips[i][0], x, y, 0.85, [C.accent1, C.accent2][i % 2], tips[i][1]);
    s.addText([{ text: tips[i][1], options: { bold: true, fontSize: 19, color: C.text1, breakLine: true } }, { text: tips[i][2], options: { fontSize: 15, color: C.accent6 } }], { x: x + 1.1, y: y - 0.15, w: 4.85, h: 1.15, valign: "middle", margin: 0, isTextBox: true });
  }
  s.addNotes("Here are our best tips. One: use trusted sources. The AI is only as good as what you give it. Two: ask specific questions. 'Compare A and B' gives a better answer than 'tell me about A'. Three: in the Sources panel you can untick sources, so the answer only uses the ones you need. Four: before you press Generate, customise the output. Tell it what to focus on, and choose the length and the language. Five: save good answers as notes to build your own revision sheet. And six, the most important: always click the citations to check that the source really says what the AI says.");

  // ================= 13. Limitations =================
  s = content("In practice", "Limitations: what to watch out for", "web");
  const cols = [
    ["What it can't do", C.accent4, md.MdWarningAmber, ["It can still make mistakes", "It only knows your sources (plus web search if you use it)", "No paywalled websites", "YouTube: public videos with captions only", "Free plan limits: 50 sources per notebook, daily limits", "Some new features: paid plans or 18+ only"]],
    ["Privacy & safety", C.accent2, md.MdLock, ["Personal accounts: content isn't used to train Google's AI models (unless you send feedback)", "School accounts: no human review, no training", "Don't upload private or sensitive information", "Follow your school's AI rules"]],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 6.15, y = 1.5;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: cols[i][0] + " card", x, y, w: 5.95, h: 4.1, rectRadius: 0.15, fill: { color: C.background2 }, line: { color: C.background2 } });
    await circleIcon(s, cols[i][2], x + 0.3, y + 0.25, 0.65, cols[i][1], cols[i][0]);
    s.addText(cols[i][0], { x: x + 1.15, y: y + 0.25, w: 4.5, h: 0.65, fontSize: 21, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(cols[i][3].map((t, j, a) => ({ text: t, options: { bullet: true, breakLine: j < a.length - 1 } })), { x: x + 0.3, y: y + 1.1, w: 5.4, h: 2.85, fontSize: 17, color: C.text1, paraSpaceAfter: 8, valign: "top", margin: 0, isTextBox: true });
  }
  s.addText("Shown under every chat: \"Gemini Notebook can be inaccurate, please double-check its responses.\"", { x: 0.6, y: 5.85, w: 12.1, h: 0.55, fontSize: 16, italic: true, color: C.accent1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Now the limits. NotebookLM is useful, but it is not perfect. It can still make mistakes, and Google itself writes under every chat that it can be inaccurate and that you should double-check. It mostly knows only your sources, so if your sources are wrong, the answers will be wrong. It cannot read paywalled websites, and YouTube videos must be public with captions. The free plan has limits, like 50 sources per notebook and daily limits. Some new features are only for paid plans or for people over 18. About privacy: for personal accounts, Google says your content is not used to train its AI models unless you send feedback. School accounts have stronger protection. Still, never upload private information, and follow your school's rules on AI.");

  // ================= 14. Takeaways =================
  pres.addSection({ title: "Wrap-up" });
  s = pres.addSlide({ masterName: "Dark", sectionTitle: "Wrap-up" });
  s.addText("Key takeaways", { x: 0.7, y: 0.6, w: 11.9, h: 0.9, fontFace: THEME.headFontFace, fontSize: 38, bold: true, color: C.background1, margin: 0, isTextBox: true });
  const tk = [
    ["Your sources, your expert", "Upload your materials and the AI answers from them"],
    ["Check the citations", "Every answer shows where it comes from"],
    ["Learn in many formats", "Podcasts, videos, mind maps, flashcards, quizzes, slides"],
    ["A partner, not a shortcut", "Use it to understand, then do the thinking yourself"],
  ];
  tk.forEach((t, i) => {
    const x = 0.7 + (i % 2) * 6.1, y = 1.85 + Math.floor(i / 2) * 2.0;
    numCircle(s, i + 1, x, y, 0.8, [C.accent1, C.accent2, C.accent3, C.accent4][i], "Takeaway " + (i + 1));
    s.addText([{ text: t[0], options: { bold: true, fontSize: 21, color: "FFFFFF", breakLine: true } }, { text: t[1], options: { fontSize: 16, color: "CFCBF2" } }], { x: x + 1.05, y: y - 0.2, w: 4.75, h: 1.25, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([{ text: "Try it today:  ", options: { color: "CFCBF2" } }, { text: "notebook.google.com", options: { bold: true, color: "FFFFFF" } }], { x: 0.7, y: 6.1, w: 11.9, h: 0.6, fontSize: 22, margin: 0, isTextBox: true });
  s.addNotes("To finish, here are four things to remember. One: NotebookLM, now Gemini Notebook, becomes an expert on the sources you give it. Two: every answer has citations, so always check them. Three: you can learn in many ways: podcasts, videos, mind maps, flashcards, quizzes and slides. Four: it is a study partner, not a shortcut. Use it to understand faster, but do the thinking and the writing yourself. You can try it today for free at notebook.google.com. Thank you! Do you have any questions?");

  // ================= 15. Sources =================
  s = content("Wrap-up", "Sources", null);
  const L = [
    ["Video: \"Master Gemini Notebook in 11 Minutes (Massive Updates)\"", "https://youtu.be/ETBy8riF4Lo"],
    ["NotebookLM is now Gemini Notebook (Jul 2026)", "https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/"],
    ["Workspace Updates: NotebookLM is now Gemini Notebook (Jul 2026)", "https://workspaceupdates.googleblog.com/2026/07/notebooklm-now-gemini-notebook.html"],
    ["Do your best research with NotebookLM (Jun 2026)", "https://blog.google/innovation-and-ai/products/notebooklm/better-research-notebooklm/"],
    ["Automatic Drive syncing (May 2026)", "https://workspaceupdates.googleblog.com/2026/05/keep-your-sources-up-to-date-with-automatic-Drive-syncing-in-NotebookLM.html"],
    ["Class notebooks in Google Classroom (Apr 2026)", "https://workspaceupdates.googleblog.com/2026/04/students-can-now-create-personal-class-notebooks-with-NotebookLM-in-Google-Classroom.html"],
    ["New ways to customize your content (Mar 2026)", "https://workspaceupdates.googleblog.com/2026/03/new-ways-to-customize-and-interact-with-your-content-in-NotebookLM.html"],
    ["Cinematic Video Overviews (Mar 2026)", "https://blog.google/innovation-and-ai/products/notebooklm/generate-your-own-cinematic-video-overviews-in-notebooklm/"],
    ["Data Tables (Dec 2025)", "https://workspaceupdates.googleblog.com/2025/12/transform-sources-structured-data-tables-notebooklm.html"],
    ["Slide Decks & Infographics (Nov 2025)", "https://workspaceupdates.googleblog.com/2025/11/workspace-nano-banana-pro.html"],
    ["Deep Research & more source types (Nov 2025)", "https://blog.google/technology/google-labs/notebooklm-deep-research-file-types/"],
    ["Flashcards, Quizzes & Reports (Sep 2025)", "https://workspaceupdates.googleblog.com/2025/09/flashcards-quizzes-reports-notebook-lm-google-education.html"],
    ["Video Overviews & upgraded Studio (Jul 2025)", "https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-video-overviews-studio-upgrades/"],
    ["Mind Maps (Mar 2025)", "https://workspaceupdates.googleblog.com/2025/03/new-features-available-in-notebooklm.html"],
    ["Help: Add sources", "https://support.google.com/notebooklm/answer/16215270"],
    ["Help: Plans & limits", "https://support.google.com/notebooklm/answer/16213268"],
    ["Help: Audio Overviews", "https://support.google.com/notebooklm/answer/16212820"],
    ["Help: Privacy", "https://support.google.com/notebooklm/answer/17004255"],
  ];
  const half = 9;
  [L.slice(0, half), L.slice(half)].forEach((col, ci) => {
    const runs = [];
    col.forEach((it, j) => {
      runs.push({ text: it[0], options: { bold: true, color: C.text1, breakLine: true } });
      runs.push({ text: it[1], options: { color: C.accent1, fontSize: 10, hyperlink: { url: it[1] }, breakLine: j < col.length - 1 } });
    });
    s.addText(runs, { x: 0.6 + ci * 6.15, y: 1.45, w: 5.95, h: 5.4, fontSize: 12, valign: "top", paraSpaceAfter: 4, margin: 0, isTextBox: true });
  });
  s.addNotes("This slide lists all our sources. The first is the YouTube video we used, which shows the tool step by step. The others are official Google pages: the Google blog, the Google Workspace Updates blog and the NotebookLM help centre. We used them to check the newest features and their dates, the free plan limits and the privacy rules. If you want to learn more, these links are a good place to start.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
