import { c as createAstro, a as createComponent, m as maybeRenderHead, d as addAttribute, b as renderTemplate, i as defineScriptVars, r as renderComponent, s as spreadAttributes, F as Fragment, u as unescapeHTML, e as renderScript, j as renderSlot, k as renderHead } from './astro/server_Ls7XsgSv.mjs';
import 'piccolore';
import 'clsx';
/* empty css                         */

const $$Astro$9 = createAstro("https://landing.custom-platform");
const $$BrandMark = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$9, $$props, $$slots);
  Astro2.self = $$BrandMark;
  const { class: className = "h-8 w-8" } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<svg${addAttribute(className, "class")} viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"> <!-- Cloud silhouette --> <path d="M13 50.5c-6.1 0-10.5-4.4-10.5-10 0-5 3.6-9.1 8.5-9.9C12.3 24.2 17.4 19 24 19c5.1 0 9.6 2.8 11.9 7 1.3-.8 2.8-1.2 4.4-1.2 4.9 0 8.9 3.6 9.5 8.3 3.9.5 6.9 3.8 6.9 7.9 0 4.4-3.6 7.5-8 7.5H13z" fill="#173B5C"></path> <!-- Pixel ascent --> <rect x="24" y="15" width="2" height="2" fill="#F26A21"></rect> <rect x="25" y="10" width="3" height="3" fill="#F26A21"></rect> <rect x="30" y="6" width="2" height="2" fill="#F26A21"></rect> <rect x="34" y="12" width="4" height="4" fill="#F26A21"></rect> <rect x="41" y="8" width="2" height="2" fill="#F26A21"></rect> <rect x="29" y="14" width="3" height="3" fill="#173B5C"></rect> <rect x="38" y="15" width="3" height="3" fill="#173B5C"></rect> <rect x="44" y="14" width="2" height="2" fill="#173B5C"></rect> <rect x="43" y="20" width="2" height="2" fill="#173B5C"></rect> <!-- Isometric cube --> <g stroke="#fff" stroke-width="1.4" stroke-linejoin="round"> <path d="M32 18 49 28 32 38 15 28z" fill="#F26A21"></path> <path d="M15 28 32 38v17L15 45z" fill="#F26A21"></path> <path d="M49 28 32 38v17l17-10z" fill="#F26A21"></path> <!-- Top grid --> <path d="M23.5 23.2 40.5 33.2M40.5 23.2 23.5 33.2"></path> <!-- Left face grid --> <path d="M20.8 31.5v17M26.5 35v17M15 39 32 49M15 45 32 55"></path> <!-- Right face grid --> <path d="M37.5 35v17M43.2 31.5v17M32 49 49 39M32 55 49 45"></path> <!-- Navy facets --> <path d="M23.5 23.2 32 28.5 26.5 31.5 18 26.2z" fill="#173B5C"></path> <path d="M26.5 35 32 38v6l-5.5-3z" fill="#173B5C"></path> <path d="M15 39 20.8 42.3v6.7L15 45.7z" fill="#173B5C"></path> <path d="M37.5 44 43.2 40.7v6.6L37.5 50.6z" fill="#173B5C"></path> <!-- Ribbon --> <path d="M21 41.5c-3.2.8-3.2 2.8 0 3.6l9 2.4c3.2.8 3.2 2.8 0 3.6l-10 2.6" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"></path> </g> </svg>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/BrandMark.astro", void 0);

const THEME_STORAGE_KEY = "fusion-theme";
const fusionApiUrl = "";
const browserApiUrl = "";
function browserEndpoint(path) {
  const normalized = `/${path.replace(/^\/+/, "")}`;
  return `${browserApiUrl.replace(/\/+$/, "")}${normalized}`;
}
const fallbackSiteName = "Custom Platforms";
const ogImage = "/favicon.svg";

const $$ThemeToggle = createComponent(($$result, $$props, $$slots) => {
  const label = "Toggle light / dark mode";
  const darkBg = "#131312";
  const lightBg = "#fcfcfa";
  const toggleExpr = [
    "dark = !dark;",
    "const root = document.documentElement;",
    "root.classList.toggle('dark', dark);",
    "root.classList.toggle('light', !dark);",
    `localStorage.setItem('${THEME_STORAGE_KEY}', dark ? 'dark' : 'light');`,
    `document.querySelector('meta[name=theme-color]')?.setAttribute('content', dark ? '${darkBg}' : '${lightBg}');`,
    "if (window.__reduxStore) {",
    "  window.__reduxStore.dispatch({ type: 'site/setTheme', payload: dark ? 'dark' : 'light' });",
    "}"
  ].join(" ");
  const storageExpr = [
    `if ($event.key === '${THEME_STORAGE_KEY}') {`,
    "dark = $event.newValue === 'dark';",
    "const root = document.documentElement;",
    "root.classList.toggle('dark', dark);",
    "root.classList.toggle('light', !dark);",
    "if (window.__reduxStore) {",
    "  window.__reduxStore.dispatch({ type: 'site/setTheme', payload: dark ? 'dark' : 'light' });",
    "}",
    "}"
  ].join(" ");
  return renderTemplate`${maybeRenderHead()}<button type="button" x-data="{ dark: document.documentElement.classList.contains('dark') }"${addAttribute(toggleExpr, "@click")}${addAttribute(storageExpr, "@storage.window")} :aria-label="dark ? 'Switch to light mode' : 'Switch to dark mode'"${addAttribute(label, "aria-label")}${addAttribute(label, "title")} class="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-op-text transition-colors duration-200 hover:bg-op-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-op-primary"> <!-- Sun — shown in dark mode (click to go light) --> <svg x-show="dark" x-cloak class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> <circle cx="12" cy="12" r="4"></circle> <path d="M12 2v2m0 16v2m10-10h-2M4 12H2m15.07-7.07-1.41 1.41M6.34 17.66l-1.41 1.41m0-14.14 1.41 1.41m11.32 11.32 1.41 1.41"></path> </svg> <!-- Moon — shown in light mode (click to go dark) --> <svg x-show="!dark" x-cloak class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path> </svg> </button>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/ThemeToggle.astro", void 0);

const LANG_META = {
  en: { code: "en", label: "English", native: "English", flag: "🇬🇧", dir: "ltr" },
  ar: { code: "ar", label: "Arabic", native: "العربية", flag: "🇸🇦", dir: "rtl" },
  sv: { code: "sv", label: "Swedish", native: "Svenska", flag: "🇸🇪", dir: "ltr" },
  fr: { code: "fr", label: "French", native: "Français", flag: "🇫🇷", dir: "ltr" },
  de: { code: "de", label: "German", native: "Deutsch", flag: "🇩🇪", dir: "ltr" },
  es: { code: "es", label: "Spanish", native: "Español", flag: "🇪🇸", dir: "ltr" },
  pt: { code: "pt", label: "Portuguese", native: "Português", flag: "🇧🇷", dir: "ltr" }
};
const LANG_CODES = ["en", "ar", "sv", "fr", "de", "es", "pt"];
const T = {
  // ── Navigation ──
  "nav_home": { en: "Home", ar: "الرئيسية", sv: "Hem", fr: "Accueil", de: "Start", es: "Inicio", pt: "Início" },
  "nav_services": { en: "Services", ar: "الخدمات", sv: "Tjänster", fr: "Services", de: "Dienste", es: "Servicios", pt: "Serviços" },
  "nav_tools": { en: "Tools", ar: "الأدوات", sv: "Verktyg", fr: "Outils", de: "Werkzeuge", es: "Herramientas", pt: "Ferramentas" },
  "nav_learning": { en: "Learn", ar: "تعلّم", sv: "Lär dig", fr: "Apprendre", de: "Lernen", es: "Aprender", pt: "Aprender" },
  "nav_blog": { en: "Blog", ar: "المدونة", sv: "Blogg", fr: "Blog", de: "Blog", es: "Blog", pt: "Blog" },
  "nav_pricing": { en: "Pricing", ar: "الأسعار", sv: "Priser", fr: "Tarifs", de: "Preise", es: "Precios", pt: "Preços" },
  "nav_about": { en: "About", ar: "حول", sv: "Om", fr: "À propos", de: "Über", es: "Acerca de", pt: "Sobre" },
  "nav_contact": { en: "Contact", ar: "اتصل بنا", sv: "Kontakt", fr: "Contact", de: "Kontakt", es: "Contacto", pt: "Contato" },
  "nav_faq": { en: "FAQ", ar: "الأسئلة", sv: "FAQ", fr: "FAQ", de: "FAQ", es: "FAQ", pt: "FAQ" },
  "nav_brand": { en: "Brand", ar: "العلامة", sv: "Varumärke", fr: "Marque", de: "Marke", es: "Marca", pt: "Marca" },
  "nav_features": { en: "Features", ar: "الميزات", sv: "Funktioner", fr: "Fonctions", de: "Funktionen", es: "Funciones", pt: "Recursos" },
  "nav_events": { en: "Events", ar: "الفعاليات", sv: "Evenemang", fr: "Événements", de: "Veranstaltungen", es: "Eventos", pt: "Eventos" },
  "nav_login": { en: "Log In", ar: "تسجيل الدخول", sv: "Logga in", fr: "Connexion", de: "Anmelden", es: "Iniciar", pt: "Entrar" },
  "nav_get_started": { en: "Get Started", ar: "ابدأ الآن", sv: "Kom igång", fr: "Démarrer", de: "Loslegen", es: "Empezar", pt: "Começar" },
  "nav_sign_out": { en: "Sign out", ar: "تسجيل الخروج", sv: "Logga ut", fr: "Déconnexion", de: "Abmelden", es: "Salir", pt: "Sair" },
  "nav_profile": { en: "Profile", ar: "الملف الشخصي", sv: "Profil", fr: "Profil", de: "Profil", es: "Perfil", pt: "Perfil" },
  // ── Auth ──
  "auth_sign_in": { en: "Sign in", ar: "تسجيل الدخول", sv: "Logga in", fr: "Connexion", de: "Anmelden", es: "Iniciar sesión", pt: "Entrar" },
  "auth_create_account": { en: "Create an account", ar: "إنشاء حساب", sv: "Skapa konto", fr: "Créer un compte", de: "Konto erstellen", es: "Crear cuenta", pt: "Criar conta" },
  "auth_forgot_password": { en: "Forgot password?", ar: "نسيت كلمة المرور؟", sv: "Glömt lösenord?", fr: "Mot de passe oublié?", de: "Passwort vergessen?", es: "¿Olvidó su contraseña?", pt: "Esqueceu a senha?" },
  "auth_email": { en: "Email", ar: "البريد الإلكتروني", sv: "E-post", fr: "Email", de: "E-Mail", es: "Correo", pt: "Email" },
  "auth_password": { en: "Password", ar: "كلمة المرور", sv: "Lösenord", fr: "Mot de passe", de: "Passwort", es: "Contraseña", pt: "Senha" },
  "auth_signing_in": { en: "Signing in…", ar: "جاري التسجيل…", sv: "Loggar in…", fr: "Connexion…", de: "Anmeldung…", es: "Iniciando…", pt: "Entrando…" },
  // ── Header status ──
  "status_online": { en: "online", ar: "متصل", sv: "online", fr: "en ligne", de: "online", es: "en línea", pt: "online" },
  // ── Footer ──
  "footer_newsletter": { en: "Newsletter", ar: "النشرة البريدية", sv: "Nyhetsbrev", fr: "Newsletter", de: "Newsletter", es: "Boletín", pt: "Newsletter" },
  "footer_subscribe": { en: "Subscribe", ar: "اشترك", sv: "Prenumerera", fr: "S'abonner", de: "Abonnieren", es: "Suscribirse", pt: "Inscrever" },
  "footer_subscribed": { en: "Subscribed. Welcome aboard.", ar: "تم الاشتراك. مرحباً بك.", sv: "Prenumererad. Välkommen.", fr: "Abonné. Bienvenue.", de: "Abonniert. Willkommen.", es: "Suscrito. Bienvenido.", pt: "Inscrito. Bem-vindo." },
  "footer_rights": { en: "All rights reserved.", ar: "جميع الحقوق محفوظة.", sv: "Alla rättigheter förbehållna.", fr: "Tous droits réservés.", de: "Alle Rechte vorbehalten.", es: "Todos los derechos reservados.", pt: "Todos os direitos reservados." },
  // ── Profile page ──
  "profile_title": { en: "Profile", ar: "الملف الشخصي", sv: "Profil", fr: "Profil", de: "Profil", es: "Perfil", pt: "Perfil" },
  "profile_manage": { en: "Manage your account, email addresses, security settings, and social connections.", ar: "إدارة حسابك وعناوين البريد الإلكتروني وإعدادات الأمان والاتصالات الاجتماعية.", sv: "Hantera ditt konto, e-postadresser, säkerhetsinställningar och sociala anslutningar.", fr: "Gérez votre compte, vos adresses email, vos paramètres de sécurité et vos connexions sociales.", de: "Verwalten Sie Ihr Konto, E-Mail-Adressen, Sicherheitseinstellungen und soziale Verbindungen.", es: "Administre su cuenta, direcciones de correo, configuración de seguridad y conexiones sociales.", pt: "Gerencie sua conta, endereços de email, configurações de segurança e conexões sociais." },
  "profile_sign_in_prompt": { en: "Sign in to view your profile", ar: "سجل الدخول لعرض ملفك الشخصي", sv: "Logga in för att se din profil", fr: "Connectez-vous pour voir votre profil", de: "Melden Sie sich an, um Ihr Profil zu sehen", es: "Inicie sesión para ver su perfil", pt: "Faça login para ver seu perfil" },
  "profile_email_addresses": { en: "Email addresses", ar: "عناوين البريد الإلكتروني", sv: "E-postadresser", fr: "Adresses email", de: "E-Mail-Adressen", es: "Direcciones de correo", pt: "Endereços de email" },
  "profile_change_password": { en: "Change password", ar: "تغيير كلمة المرور", sv: "Ändra lösenord", fr: "Changer le mot de passe", de: "Passwort ändern", es: "Cambiar contraseña", pt: "Alterar senha" },
  "profile_security_mfa": { en: "Security & MFA", ar: "الأمان والمصادقة", sv: "Säkerhet & MFA", fr: "Sécurité & MFA", de: "Sicherheit & MFA", es: "Seguridad & MFA", pt: "Segurança & MFA" },
  "profile_social": { en: "Social connections", ar: "الاتصالات الاجتماعية", sv: "Sociala anslutningar", fr: "Connexions sociales", de: "Soziale Verbindungen", es: "Conexiones sociales", pt: "Conexões sociais" },
  "profile_api_access": { en: "API access", ar: "الوصول إلى API", sv: "API-åtkomst", fr: "Accès API", de: "API-Zugriff", es: "Acceso API", pt: "Acesso API" },
  // ── Cookie consent ──
  "cookie_title": { en: "This site uses cookies", ar: "يستخدم هذا الموقع ملفات تعريف الارتباط", sv: "Denna webbplats använder cookies", fr: "Ce site utilise des cookies", de: "Diese Website verwendet Cookies", es: "Este sitio usa cookies", pt: "Este site usa cookies" },
  "cookie_accept": { en: "Accept", ar: "قبول", sv: "Acceptera", fr: "Accepter", de: "Akzeptieren", es: "Aceptar", pt: "Aceitar" },
  "cookie_deny": { en: "Deny", ar: "رفض", sv: "Neka", fr: "Refuser", de: "Ablehnen", es: "Rechazar", pt: "Recusar" },
  // ── Blog ──
  "blog_all_posts": { en: "All posts", ar: "جميع المنشورات", sv: "Alla inlägg", fr: "Tous les articles", de: "Alle Beiträge", es: "Todas las publicaciones", pt: "Todos os posts" },
  "blog_post_comment": { en: "Post comment", ar: "نشر تعليق", sv: "Skicka kommentar", fr: "Publier", de: "Kommentieren", es: "Publicar", pt: "Publicar" },
  "blog_posting": { en: "Posting…", ar: "جاري النشر…", sv: "Skickar…", fr: "Publication…", de: "Senden…", es: "Publicando…", pt: "Publicando…" },
  "blog_share_thoughts": { en: "Share your thoughts...", ar: "شارك بأفكارك...", sv: "Dela dina tankar...", fr: "Partagez vos réflexions...", de: "Teilen Sie Ihre Gedanken...", es: "Comparta sus ideas...", pt: "Compartilhe seus pensamentos..." },
  // ── FAQ ──
  "faq_general": { en: "General", ar: "عام", sv: "Allmänt", fr: "Général", de: "Allgemein", es: "General", pt: "Geral" },
  "faq_search": { en: "Search the FAQ…", ar: "ابحث في الأسئلة…", sv: "Sök i FAQ…", fr: "Rechercher…", de: "FAQ durchsuchen…", es: "Buscar…", pt: "Pesquisar…" },
  "faq_no_results": { en: "No questions yet. Ask us one.", ar: "لا توجد أسئلة بعد. اسألنا.", sv: "Inga frågor än. Fråga oss.", fr: "Pas encore de questions. Posez-en une.", de: "Noch keine Fragen. Fragen Sie uns.", es: "Aún no hay preguntas. Pregúntenos.", pt: "Nenhuma pergunta ainda. Pergunte-nos." },
  // ── CTA / General ──
  "cta_github": { en: "View on GitHub", ar: "عرض على GitHub", sv: "Visa på GitHub", fr: "Voir sur GitHub", de: "Auf GitHub ansehen", es: "Ver en GitHub", pt: "Ver no GitHub" },
  "cta_contact": { en: "Contact us", ar: "اتصل بنا", sv: "Kontakta oss", fr: "Contactez-nous", de: "Kontaktieren Sie uns", es: "Contáctenos", pt: "Fale conosco" },
  "cta_products": { en: "Explore products", ar: "استكشف المنتجات", sv: "Utforska produkter", fr: "Explorer les produits", de: "Produkte entdecken", es: "Explorar productos", pt: "Explorar produtos" },
  "cta_about": { en: "About the engineer", ar: "عن المهندس", sv: "Om ingenjören", fr: "À propos", de: "Über den Entwickler", es: "Sobre el ingeniero", pt: "Sobre o engenheiro" },
  "cta_meet_team": { en: "Meet the team", ar: "تعرف على الفريق", sv: "Möt teamet", fr: "Rencontrez l'équipe", de: "Team kennenlernen", es: "Conozca al equipo", pt: "Conheça a equipe" },
  // ── Theme ──
  "theme_light": { en: "Light mode", ar: "الوضع الفاتح", sv: "Ljust läge", fr: "Mode clair", de: "Heller Modus", es: "Modo claro", pt: "Modo claro" },
  "theme_dark": { en: "Dark mode", ar: "الوضع الداكن", sv: "Mörkt läge", fr: "Mode sombre", de: "Dunkler Modus", es: "Modo oscuro", pt: "Modo escuro" },
  // ── Comments ──
  "comments_title": { en: "Comments", ar: "تعليقات", sv: "Kommentarer", fr: "Commentaires", de: "Kommentare", es: "Comentarios", pt: "Comentários" },
  "comments_sign_in": { en: "Sign in to join the conversation.", ar: "سجل الدخول للانضمام إلى المحادثة.", sv: "Logga in för att delta i konversationen.", fr: "Connectez-vous pour participer.", de: "Melden Sie sich an, um teilzunehmen.", es: "Inicie sesión para participar.", pt: "Faça login para participar." },
  "comments_as": { en: "Commenting as", ar: "التعليق باسم", sv: "Kommenterar som", fr: "Commentaire en tant que", de: "Kommentar als", es: "Comentando como", pt: "Comentando como" }
};

var __freeze$4 = Object.freeze;
var __defProp$4 = Object.defineProperty;
var __template$4 = (cooked, raw) => __freeze$4(__defProp$4(cooked, "raw", { value: __freeze$4(cooked.slice()) }));
var _a$4;
const $$Astro$8 = createAstro("https://landing.custom-platform");
const $$LanguageSwitcher = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$8, $$props, $$slots);
  Astro2.self = $$LanguageSwitcher;
  const langs = LANG_CODES.map((code) => ({
    code,
    native: LANG_META[code].native,
    flag: LANG_META[code].flag,
    dir: LANG_META[code].dir
  }));
  const defaultLang = "en";
  const langsJson = JSON.stringify(langs);
  const apiBase = browserEndpoint("/apis/content/languages/").replace(/\/apis\/content\/languages\//, "");
  const setlangUrl = browserEndpoint("/i18n/setlang/");
  const langDirs = Object.fromEntries(
    Object.entries(LANG_META).map(([code, meta]) => [code, meta.dir])
  );
  const { align = "end" } = Astro2.props;
  return renderTemplate(_a$4 || (_a$4 = __template$4(["<script>(function(){", "\n  window.__FUSION_LANGS = JSON.parse(langsJson);\n  // Inline twin of resolveRequestLang() (src/lib/translations.ts): an inline\n  // script cannot reference a module-scope function \u2014 that throws and takes\n  // every global below with it. Same precedence order as the pre-paint script\n  // in Layout.astro: ?lang= > cookie > storage > browser > default.\n  window.resolveRequestLang = function (supported, fallback) {\n    var dirs = langDirs;\n    var codes = supported && supported.length ? supported : Object.keys(dirs);\n    var accept = function (value) {\n      return value && dirs[value] && codes.indexOf(value) !== -1 ? value : null;\n    };\n    var fromQuery = /[?&]lang=([a-zA-Z-]+)/.exec(location.search);\n    if (fromQuery) {\n      var queryCode = accept(decodeURIComponent(fromQuery[1]));\n      if (queryCode) return { code: queryCode, source: 'query', dir: dirs[queryCode] };\n    }\n    var cookie = /(?:^|; )django_language=([^;]+)/.exec(document.cookie);\n    if (cookie) {\n      var cookieCode = accept(decodeURIComponent(cookie[1]));\n      if (cookieCode) return { code: cookieCode, source: 'cookie', dir: dirs[cookieCode] };\n    }\n    try {\n      var stored = accept(sessionStorage.getItem('fusion-lang')) ||\n        accept(localStorage.getItem('fusion-lang'));\n      if (stored) return { code: stored, source: 'storage', dir: dirs[stored] };\n    } catch (error) { /* storage unavailable */ }\n    var browserCode = navigator.language ? accept(navigator.language.split('-')[0]) : null;\n    if (browserCode) return { code: browserCode, source: 'browser', dir: dirs[browserCode] };\n    var fallbackCode = fallback || defaultLang;\n    return { code: fallbackCode, source: 'default', dir: dirs[fallbackCode] || 'ltr' };\n  };\n  window.__FUSION_DEFAULT_LANG = defaultLang;\n  window.__FUSION_API_BASE = apiBase;\n  window.__FUSION_SETLANG_URL = setlangUrl;\n})();<\/script> ", `<div class="relative" x-data="{
    open: false,
    active: window.__FUSION_DEFAULT_LANG,
    langs: window.__FUSION_LANGS,
    async init() {
      try {
        const res = await fetch(window.__FUSION_API_BASE + '/apis/content/languages/', { credentials: 'include', headers: { Accept: 'application/json' } });
        if (res.ok) {
          const data = await res.json();
          if (data && Array.isArray(data.languages) && data.languages.length) {
            this.langs = data.languages.map((lang) => {
              const bundled = window.__FUSION_LANGS.find((l) => l.code === lang.code);
              return {
                code: lang.code,
                native: lang.native || bundled?.native || lang.code,
                flag: lang.flag || bundled?.flag || '\u{1F310}',
                dir: lang.dir === 'rtl' ? 'rtl' : 'ltr',
              };
            });
          }
          // If no stored preference, trust the server-side default.
          const hasStored = sessionStorage.getItem('fusion-lang') || localStorage.getItem('fusion-lang') || document.cookie.match(/(?:^|; )django_language=/);
          if (!hasStored && data.language) this.active = data.language;
        }
      } catch { /* backend offline \u2014 keep bundled catalog */ }

      // One precedence order for the whole road \u2014 the same one the pre-paint
      // script in Layout.astro uses: ?lang= > django_language cookie >
      // sessionStorage/localStorage > browser > the server-reported default
      // below. Keeping both sides on one resolver is what makes a shareable
      // ?lang= link land on the right language instead of being overridden by
      // an older stored choice.
      const codes = this.langs.map((lang) => lang.code);
      const resolved = window.resolveRequestLang(codes, this.active || 'en');
      this.apply(resolved.code, resolved.source !== 'cookie' && resolved.source !== 'default');
    },
    async apply(code, persist = true) {
      const meta = this.langs.find((l) => l.code === code);
      if (!meta) return;
      const previous = this.active;
      this.active = code;
      document.documentElement.lang = code;
      document.documentElement.dir = meta.dir;
      if (persist) {
        try {
          sessionStorage.setItem('fusion-lang', code);
          localStorage.setItem('fusion-lang', code);
          // Establish the CSRF cookie before the state-changing request.
          await fetch(window.__FUSION_API_BASE + '/apis/content/languages/', { credentials: 'include', headers: { Accept: 'application/json' } });
          const csrfToken = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || '';
          const response = await fetch(window.__FUSION_SETLANG_URL || '/i18n/setlang/', {
            method: 'POST',
            credentials: 'include',
            headers: {
              'Content-Type': 'application/x-www-form-urlencoded',
              'X-CSRFToken': csrfToken,
              Accept: 'application/json',
            },
            body: new URLSearchParams({ language: code }),
          });
          if (!response.ok) throw new Error('Language request failed (' + response.status + ')');
        } catch (error) {
          console.error('Language persistence failed', error);
          this.active = previous;
          try {
            sessionStorage.setItem('fusion-lang', previous);
            localStorage.setItem('fusion-lang', previous);
          } catch { /* noop */ }
          document.documentElement.lang = previous;
          const prevMeta = this.langs.find((l) => l.code === previous);
          if (prevMeta) document.documentElement.dir = prevMeta.dir;
        }
      }
      this.open = false;
      window.dispatchEvent(new CustomEvent('fusion:lang-changed', { detail: { code } }));
    },
    currentFlag() {
      return this.langs.find((l) => l.code === this.active)?.flag || '\u{1F310}';
    },
  }" @keydown.escape.window="open = false" @click.outside="open = false"> <button type="button" class="flex items-center gap-1.5 rounded-md border border-op-line bg-op-card px-2.5 py-1.5 text-sm font-medium text-op-ink transition-colors hover:border-op-link/50" @click="open = !open" aria-haspopup="listbox" :aria-expanded="open.toString()" aria-label="Change language" title="Change language"> <span class="text-base leading-none" aria-hidden="true" x-text="currentFlag()"></span> <span class="hidden sm:inline font-mono text-[0.72rem] uppercase tracking-[0.08em]" x-text="active"></span> <svg class="h-3 w-3 text-op-muted transition-transform" :class="open && 'rotate-180'" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path> </svg> </button> <div x-show="open" x-cloak @click.self="open = false"`, ` role="listbox" aria-label="Select language"> <template x-for="lang in langs" :key="lang.code"> <button type="button" role="option" :aria-selected="active === lang.code" class="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors hover:bg-op-card" :class="active === lang.code ? 'text-op-link font-semibold' : 'text-op-ink'" @click="apply(lang.code)" @keydown.enter.prevent="apply(lang.code)"> <span class="text-base" aria-hidden="true" x-text="lang.flag"></span> <span x-text="lang.native"></span> <span x-show="active === lang.code" class="ml-auto text-op-link" aria-hidden="true">\u2713</span> </button> </template> </div> </div>`])), defineScriptVars({ langsJson, defaultLang, apiBase, setlangUrl, langDirs }), maybeRenderHead(), addAttribute(`absolute ${align === "start" ? "start-0" : "end-0"} mt-2 w-48 rounded-xl border border-op-line bg-op-paper p-1.5 shadow-xl`, "class"));
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/LanguageSwitcher.astro", void 0);

const SUPPORTED_LANGUAGE_CODES = ["en", "ar", "sv", "fr", "de", "es", "pt"];
const CONTENT_LANGUAGE = (() => {
  return "en";
})();
const LANGUAGE_STORAGE_KEY = "fusion-lang";
function getStoredContentLanguage(fallback = CONTENT_LANGUAGE) {
  if (typeof window === "undefined") return fallback;
  try {
    const stored = window.sessionStorage.getItem(LANGUAGE_STORAGE_KEY) || window.localStorage.getItem(LANGUAGE_STORAGE_KEY) || document.cookie.match(/(?:^|; )django_language=([^;]+)/)?.[1];
    return SUPPORTED_LANGUAGE_CODES.includes(stored) ? stored : fallback;
  } catch {
    return fallback;
  }
}
const API_BASE = // Use an explicit IPv4 loopback by default. On Linux, `localhost` can
// resolve to ::1 first while Django's development server is bound to
// 127.0.0.1, which makes Astro's static build fail with ECONNREFUSED.
"http://127.0.0.1:8074";
async function fetchJSON(path, language = getStoredContentLanguage()) {
  const hasLanguage = /[?&](?:lang|language)=/.test(path);
  const separator = path.includes("?") ? "&" : "?";
  const url = `${API_BASE}${path}${hasLanguage ? "" : `${separator}lang=${encodeURIComponent(language)}`}`;
  const res = await fetch(url, {
    credentials: "include",
    headers: { Accept: "application/json", "Accept-Language": language }
  });
  if (!res.ok) {
    throw new Error(`API ${path} returned ${res.status}`);
  }
  return res.json();
}
function fetchAssets() {
  return fetchJSON("/apis/assets/");
}
function fetchSiteSettings() {
  return fetchJSON("/apis/site/settings/");
}
function fetchNavigation(language = CONTENT_LANGUAGE, path) {
  const params = new URLSearchParams();
  if (language !== "en") params.set("lang", language);
  if (path) params.set("path", path);
  const query = params.toString() ? `?${params.toString()}` : "";
  return fetchJSON(`/apis/navigation/${query}`);
}
function fetchFragmentContract() {
  return fetchJSON("/apis/fragments/");
}
function fetchContact() {
  return fetchJSON("/apis/contact/");
}
function sectionHead(pageData, field) {
  return pageData?.sections?.find((section) => section.field === field);
}
const COURSE_CONTENT_VERSION = "2026-08-08-medical-catalog-v2";
async function fetchCourseList() {
  const firstPage = await fetchJSON(`/api/courses/?page=1&per_page=100&content_version=${COURSE_CONTENT_VERSION}`);
  const pages = [firstPage];
  for (let page = 2; page <= firstPage.pagination.total_pages; page += 1) {
    pages.push(await fetchJSON(`/api/courses/?page=${page}&per_page=100&content_version=${COURSE_CONTENT_VERSION}`));
  }
  return {
    data: pages.flatMap((page) => page.data),
    pagination: {
      ...firstPage.pagination,
      per_page: 100,
      total_pages: pages.length
    }
  };
}
function fetchCourseDetail(slug) {
  return fetchJSON(`/api/courses/${encodeURIComponent(slug)}/?content_version=${COURSE_CONTENT_VERSION}`);
}
function fetchPageData(slug, language = CONTENT_LANGUAGE) {
  const query = language === "en" ? "" : `?lang=${encodeURIComponent(language)}`;
  return fetchJSON(`/apis/pages/${slug}/${query}`);
}
function fetchPageList() {
  return fetchJSON("/apis/pages/");
}
async function fetchFragment(slug, language = getStoredContentLanguage(), options = {}) {
  const params = new URLSearchParams({ lang: language });
  if (options.embed) params.set("embed", options.embed);
  const query = `?${params.toString()}`;
  const url = `${API_BASE}/fragment/pages/${slug}/${query}`;
  const res = await fetch(url, {
    credentials: "include",
    headers: { Accept: "text/html", "Accept-Language": language }
  });
  if (!res.ok) {
    throw new Error(`Fragment ${slug} returned ${res.status}`);
  }
  return res.text();
}
const cache = /* @__PURE__ */ new Map();
const TTL = Infinity;
async function fetchCached(key, fetcher) {
  const cached = cache.get(key);
  if (cached && Date.now() - cached.ts < TTL) {
    return cached.data;
  }
  const data = await fetcher();
  cache.set(key, { data, ts: Date.now() });
  return data;
}
const cachedAssets = () => fetchCached("assets", fetchAssets);
const cachedSiteSettings = () => fetchCached("settings", fetchSiteSettings);
const cachedNavigation = (path, language = CONTENT_LANGUAGE) => fetchCached(`navigation:${language}:${path ?? ""}`, () => fetchNavigation(language, path));
const cachedContact = () => fetchCached("contact", fetchContact);
const cachedPageData = (slug, language = CONTENT_LANGUAGE) => fetchCached(`page:${slug}:${language}`, () => fetchPageData(slug, language));
const cachedFragment = (slug, language = CONTENT_LANGUAGE, options = {}) => fetchCached(
  `fragment:${slug}:${language}:${options.embed || ""}`,
  () => fetchFragment(slug, language, options)
);
const cachedFragmentContract = () => fetchCached("fragment-contract", fetchFragmentContract);
async function cachedFragmentRoutes() {
  try {
    return (await cachedFragmentContract()).routes ?? {};
  } catch {
    return {};
  }
}

const HTMX_NAV_DEFAULTS = {
  target: "#page-region",
  swap: "innerHTML",
  pushUrl: true,
  endpointTemplate: "/fragment/pages/{slug}/",
  siteName: "",
  navAttribute: "data-fusion-nav",
  activeClass: "nav-link--active",
  scrollToTop: true
};
const NON_FRAGMENT_PREFIXES = [
  "/admin",
  "/django-admin",
  "/accounts",
  "/api/",
  "/apis/",
  "/fragment/",
  "/learning",
  "/invite",
  "/tasks",
  "/documents",
  "/fusion",
  "/components",
  "/i18n/",
  "/static",
  "/media"
];
const FILE_EXTENSION = /\.[a-z0-9]{1,6}$/i;
function fragmentPath(href) {
  const raw = String(href || "").trim();
  if (!raw || raw.startsWith("#") || raw.startsWith("mailto:") || raw.startsWith("tel:")) {
    return null;
  }
  if (/^[a-z][a-z0-9+.-]*:/i.test(raw) && !raw.startsWith("/")) {
    if (typeof window === "undefined") return null;
    try {
      const url = new URL(raw, window.location.origin);
      if (url.origin !== window.location.origin) return null;
      return normalizePath(url.pathname);
    } catch {
      return null;
    }
  }
  const hashless = raw.split("#")[0] ?? "";
  const withoutHash = hashless.split("?")[0] ?? "";
  if (!withoutHash.startsWith("/")) return null;
  return normalizePath(withoutHash);
}
function normalizePath(path) {
  const clean = path.split("?")[0] ?? path;
  if (clean === "/" || clean === "") return "/";
  return (clean.startsWith("/") ? clean : `/${clean}`).replace(/\/+$/, "/");
}
function isFragmentNavigable(href) {
  const path = fragmentPath(href);
  if (!path) return false;
  if (FILE_EXTENSION.test(path)) return false;
  if (NON_FRAGMENT_PREFIXES.some((prefix) => path.startsWith(prefix))) return false;
  return true;
}
function fragmentSlug(path) {
  const normalized = normalizePath(path);
  if (normalized === "/") return "home";
  const segments = normalized.split("/").filter(Boolean);
  return segments[segments.length - 1] || "home";
}
function htmxNavAttributes(href, options = {}) {
  const merged = { ...HTMX_NAV_DEFAULTS, ...options };
  const path = fragmentPath(href);
  if (!path || !isFragmentNavigable(href)) return null;
  const override = merged.endpointFor?.(path);
  const endpoint = override && override.length > 0 ? override : merged.endpointTemplate.replace("{slug}", encodeURIComponent(fragmentSlug(path)));
  return {
    "hx-get": endpoint,
    "hx-target": merged.target,
    "hx-swap": merged.swap,
    "hx-push-url": merged.pushUrl ? path : "false",
    // Marker for the post-swap active-state sync (both roads emit it: this
    // module on the Astro side, {% hx_nav %} on the Django side).
    [merged.navAttribute]: "true"
  };
}

const $$Astro$7 = createAstro("https://landing.custom-platform");
const $$Header = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$7, $$props, $$slots);
  Astro2.self = $$Header;
  const { siteName = "Custom Platforms", navItems } = Astro2.props;
  const fragmentRoutes = await cachedFragmentRoutes();
  const hxAttrs = (href) => htmxNavAttributes(href, {
    endpointFor: (path) => fragmentRoutes[path]?.endpoint ?? null
  }) ?? {};
  const pathname = Astro2.url.pathname;
  const navTranslationKey = (href) => {
    const path = href.split("#")[0].replace(/\/$/, "") || "/";
    const keys = {
      "/": "nav_home",
      "/services": "nav_services",
      "/products": "nav_tools",
      "/blog": "nav_blog",
      "/pricing": "nav_pricing",
      "/about": "nav_about",
      "/contact": "nav_contact",
      "/learning": "nav_learning",
      "/faq": "nav_faq",
      "/brand": "nav_brand",
      "/events": "nav_events",
      "/services/benefits": "nav_features"
    };
    return keys[path];
  };
  const isActive = (href) => {
    if (href === "/") return pathname === "/";
    if (href.startsWith("/#")) return pathname === "/" || pathname === "/index";
    return pathname.startsWith(href.split("#")[0]);
  };
  const displayNav = navItems && navItems.length > 0 ? navItems : [
    { label: "Home", href: "/" },
    { label: "Services", href: "/services/" },
    { label: "Awards", href: "/products/" },
    { label: "Benefits", href: "/services/benefits/" },
    { label: "Blog", href: "/blog/" },
    { label: "Pricing", href: "/pricing/" },
    { label: "About", href: "/about/" },
    { label: "Contact", href: "/contact/" }
  ];
  return renderTemplate`${maybeRenderHead()}<header class="sticky top-0 z-50 border-b border-op-line backdrop-blur-md transition ease-[var(--op-ease-out)] duration-300 motion-reduce:transition-none" x-data="{ open: false, scrolled: false, authed: false, user: null, authLoading: true, modules: [], cartCount: 0,
    async checkCart() {
      try {
        const res = await fetch('/apis/ecomm/cart/', { credentials: 'include', headers: { Accept: 'application/json' } });
        if (res.ok) {
          const data = await res.json();
          this.cartCount = Number(data.cart?.count) || 0;
        }
      } catch (e) { /* keep the last known count */ }
    },
    syncCart(event) {
      const count = event?.detail?.count;
      if (typeof count === 'number') this.cartCount = count;
      else this.checkCart();
    },
    async checkAuth() {
      try {
        const res = await fetch('/apis/auth/status/', { credentials: 'include', headers: { Accept: 'application/json' } });
        if (res.ok) {
          const data = await res.json();
          this.authed = data.authenticated;
          this.user = data.user;
          this.modules = Array.isArray(data.modules) ? data.modules : [];
        }
      } catch (e) { /* offline or backend down — stay logged-out */ }
      finally { this.authLoading = false; }
    },
    async logout() {
      const csrf = decodeURIComponent(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] || '');
      try {
        const res = await fetch(window.__FUSION_AUTH?.session || '/api/auth/browser/v1/auth/session', {
          method: 'DELETE', credentials: 'include',
          headers: { Accept: 'application/json', 'X-CSRFToken': csrf },
        });
        if (!res.ok) {
          window.__showToast?.('Could not sign out — please try again.', 'error');
          return;
        }
      } catch (e) {
        window.__showToast?.('Could not sign out — please try again.', 'error');
        return;
      }
      window.location.href = '/';
    },
    userInitial() { return this.user?.display?.[0]?.toUpperCase() || '?'; },
    init() { this.checkAuth(); this.checkCart(); },
  }" @fusion:cart-changed.window="syncCart($event)" x-bind:style="scrolled
    ? 'background-color: hsl(var(--op-paper) / 0.98); box-shadow: 0 1px 0 hsl(var(--op-line) / 0.6), 0 14px 36px -20px hsl(var(--op-ink) / 0.45);'
    : 'background-color: hsl(var(--op-paper) / 0.92); box-shadow: 0 1px 0 hsl(var(--op-line) / 0.6), 0 12px 32px -24px hsl(var(--op-ink) / 0.4)'" @fusion:header-scrolled.window="scrolled = $event.detail.scrolled"> <div class="container-fusion"> <div class="flex h-16 items-center justify-between"> <!-- Wordmark: cloud/cube mark + custom-platform lockup --> <a href="/" class="flex items-center gap-2.5"${addAttribute(siteName, "aria-label")}> <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-white ring-1 ring-black/5"> ${renderComponent($$result, "BrandMark", $$BrandMark, { "class": "h-7 w-7" })} </span> <span class="font-display text-[1.05rem] font-bold leading-none tracking-tight"> <span class="text-[#173B5C] dark:text-op-ink">structa</span><span class="text-[#F26A21]">.cloud</span> </span> </a> <!-- Desktop Navigation — lg and up. Below lg the 7-item nav plus the
           brand and controls cannot fit a 1024px row, so tablets keep the
           hamburger menu (the row fits comfortably from lg = 1024px). --> <nav class="hidden items-center gap-7 lg:flex" aria-label="Main"> ${displayNav.map((link) => {
    const active = isActive(link.href);
    const hasChildren = !!(link.children && link.children.length > 0);
    return renderTemplate`<div class="relative" x-data="{
                open: false,
                hoverTimer: null,
                openSoon() { this.cancelClose(); this.hoverTimer = setTimeout(() => { this.open = true; }, 120); },
                cancelClose() { if (this.hoverTimer) { clearTimeout(this.hoverTimer); this.hoverTimer = null; } },
                closeSoon() { this.cancelClose(); this.hoverTimer = setTimeout(() => { this.open = false; }, 180); },
                toggle(e) { this.cancelClose(); this.open = !this.open; if (this.open && e) { e.preventDefault(); } },
                close() { this.cancelClose(); this.open = false; },
              }" @mouseenter="openSoon()" @mouseleave="closeSoon()" @focusin="openSoon()" @focusout="closeSoon()" @click.outside="close()" @keydown.escape.window="open = false"> <a${addAttribute(link.href, "href")}${spreadAttributes(hxAttrs(link.href))}${addAttribute([
      "nav-link flex items-center gap-1 text-[0.9rem]",
      active ? "nav-link--active font-medium text-op-ink" : "text-op-muted hover:text-op-ink"
    ], "class:list")}${addAttribute(hasChildren ? "true" : void 0, "aria-haspopup")}${addAttribute(hasChildren ? "open.toString()" : void 0, "x-bind:aria-expanded")} @click="toggle($event)"> <span${addAttribute(navTranslationKey(link.href), "data-i18n")}>${link.label}</span> ${hasChildren && renderTemplate`<svg class="h-3 w-3 text-op-muted transition-transform duration-200" :class="open && 'rotate-180'" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path> </svg>`} </a> ${hasChildren && renderTemplate`<div x-show="open" x-cloak x-transition:enter="transition ease-out duration-150" x-transition:enter-start="opacity-0 translate-y-1" x-transition:enter-end="opacity-100 translate-y-0" x-transition:leave="transition ease-in duration-100" x-transition:leave-start="opacity-100" x-transition:leave-end="opacity-0" class="absolute left-0 top-full z-40 pt-2" @mouseenter="cancelClose()" @mouseleave="closeSoon()"> <div class="min-w-[13rem] rounded-xl border border-op-line bg-op-paper p-1.5 shadow-xl"> ${link.children.map((child) => renderTemplate`<a${addAttribute(child.href, "href")}${spreadAttributes(hxAttrs(child.href))} @click="close()"${addAttribute([
      "flex items-center justify-between gap-3 rounded-lg px-3 py-2 text-[0.85rem] transition-colors",
      child.active ? "bg-op-line/40 font-medium text-op-ink" : "text-op-muted hover:bg-op-card hover:text-op-ink"
    ], "class:list")}> <span>${child.label}</span> ${child.active && renderTemplate`<span class="text-op-link" aria-hidden="true">✓</span>`} </a>`)} </div> </div>`} </div>`;
  })} </nav> <!-- CTA + Theme toggle (desktop) --> <div class="hidden items-center gap-3 md:flex"> <span class="status-line mr-1 hidden lg:inline-flex"><span class="dot" aria-hidden="true"></span><span data-i18n="status_online">online</span></span> ${renderComponent($$result, "LanguageSwitcher", $$LanguageSwitcher, {})} ${renderComponent($$result, "ThemeToggle", $$ThemeToggle, {})} <a href="/components/ecomm/" data-cart-link x-show="cartCount > 0" x-cloak aria-label="Shopping cart" class="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-op-text transition-colors duration-200 hover:bg-op-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-op-primary"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> <path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13 5.4 5M7 13l-2.3 2.3c-.6.6-.2 1.7.7 1.7H17m0 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm-8 2a2 2 0 1 1-4 0 2 2 0 0 1 4 0z"></path> </svg> <span class="absolute -right-1 -top-1 inline-flex min-w-[1.1rem] items-center justify-center rounded-full border border-op-line bg-op-card px-1 font-mono text-[0.62rem] leading-[1.05rem] text-op-ink" x-text="cartCount"></span> </a> <!-- Logged out: Log In + Get Started — xl and up. The auth buttons
             are the widest control pair; showing them below xl pushes the
             lg row past 1024px. Tablets reach them via the mobile menu. --> <template x-if="!authLoading && !authed"> <div class="hidden items-center gap-3 xl:flex"> <button type="button" class="btn-secondary !h-9 !px-4 !py-0 text-[0.85rem]" @click="$dispatch('fusion:open-login')" data-testid="header-login-btn"> <span data-i18n="nav_login">Log In</span></button> <a href="/contact/" class="btn-primary !h-9 !px-4 !py-0 text-[0.85rem]" data-i18n="nav_get_started">Get Started</a> </div> </template> <!-- Logged in: user dropdown — xl and up (same fit constraint as
             the logged-out buttons; the mobile menu covers auth below xl). --> <template x-if="!authLoading && authed"> <div class="relative hidden items-center xl:flex" x-data="{ userMenu: false }" @keydown.escape.window="userMenu = false"> <button type="button" class="flex items-center gap-2 rounded-full border border-op-line bg-op-card px-3 py-1.5 text-sm font-medium text-op-ink transition-[border-color,box-shadow] hover:border-op-link/50 hover:shadow-sm" @click="userMenu = !userMenu" aria-haspopup="true" :aria-expanded="userMenu.toString()"> <span class="inline-flex h-7 w-7 items-center justify-center rounded-full bg-op-link text-xs font-bold text-white" x-text="userInitial()"></span> <span class="hidden lg:inline max-w-[120px] truncate" x-text="user?.display"></span> <svg class="h-3.5 w-3.5 text-op-muted transition-transform" :class="userMenu && 'rotate-180'" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path> </svg> </button> <div x-show="userMenu" x-cloak x-transition:enter="transition ease-out duration-150" x-transition:enter-start="opacity-0 scale-95 -translate-y-1" x-transition:enter-end="opacity-100 scale-100 translate-y-0" x-transition:leave="transition ease-in duration-100" x-transition:leave-start="opacity-100" x-transition:leave-end="opacity-0" @click.self="userMenu = false" class="absolute right-0 mt-2 w-56 rounded-xl border border-op-line bg-op-paper p-2 shadow-xl"> <div class="border-b border-op-line px-3 pb-2.5 pt-1.5"> <p class="text-sm font-medium text-op-ink" x-text="user?.display"></p> <p class="text-xs text-op-muted truncate" x-text="user?.email"></p> </div> <div class="mt-1.5 space-y-0.5"> <a href="/profile/" @click="userMenu = false" class="flex items-center gap-2.5 rounded-md px-3 py-2 text-sm text-op-ink transition-colors hover:bg-op-card hover:text-op-link"> <svg class="h-4 w-4 text-op-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg> <span data-i18n="nav_profile">Profile</span> </a>  <template x-for="m in modules" :key="m.href"> <a :href="m.href" :data-fusion-module="m.plugin" @click="userMenu = false" class="flex items-center gap-2.5 rounded-md px-3 py-2 text-sm text-op-ink transition-colors hover:bg-op-card hover:text-op-link"> <svg class="h-4 w-4 text-op-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h8m-8 6h16"></path></svg> <span x-text="m.label"></span> </a> </template> <a href="/accounts/email/" @click="userMenu = false" class="flex items-center gap-2.5 rounded-md px-3 py-2 text-sm text-op-ink transition-colors hover:bg-op-card hover:text-op-link"> <svg class="h-4 w-4 text-op-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg> <span data-i18n="profile_email_addresses">Email addresses</span> </a> <a href="/accounts/password/change/" @click="userMenu = false" class="flex items-center gap-2.5 rounded-md px-3 py-2 text-sm text-op-ink transition-colors hover:bg-op-card hover:text-op-link"> <svg class="h-4 w-4 text-op-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"></path></svg> <span data-i18n="profile_change_password">Change password</span> </a> <a href="/accounts/2fa/" @click="userMenu = false" class="flex items-center gap-2.5 rounded-md px-3 py-2 text-sm text-op-ink transition-colors hover:bg-op-card hover:text-op-link"> <svg class="h-4 w-4 text-op-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path></svg> <span data-i18n="profile_security_mfa">Security &amp; MFA</span> </a> </div> <hr class="my-1.5 border-op-line"> <button type="button" @click="userMenu = false; logout()" class="flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm text-red-500 transition-colors hover:bg-red-50"> <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path></svg> <span data-i18n="nav_sign_out">Sign out</span> </button> </div> </div> </template> <!-- Loading: subtle placeholder --> <template x-if="authLoading"> <span class="inline-block h-4 w-16 animate-fusion-pulse rounded bg-op-line/60"></span> </template> </div> <!-- Mobile controls: theme toggle + menu button — below lg (tablets
           included; the full nav only renders from lg up). --> <div class="flex items-center gap-2 lg:hidden"> <a href="/components/ecomm/" data-cart-link x-show="cartCount > 0" x-cloak aria-label="Shopping cart" class="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-op-text transition-colors hover:bg-op-muted"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> <path d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13 5.4 5M7 13l-2.3 2.3c-.6.6-.2 1.7.7 1.7H17m0 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm-8 2a2 2 0 1 1-4 0 2 2 0 0 1 4 0z"></path> </svg> <span class="absolute -right-1 -top-1 inline-flex min-w-[1.1rem] items-center justify-center rounded-full border border-op-line bg-op-card px-1 font-mono text-[0.62rem] leading-[1.05rem] text-op-ink" x-text="cartCount"></span> </a> ${renderComponent($$result, "ThemeToggle", $$ThemeToggle, {})} <button type="button" class="flex h-10 w-10 items-center justify-center rounded-md text-op-ink transition-colors hover:bg-op-line/40" aria-label="Toggle navigation menu" aria-expanded="false" :aria-expanded="open.toString()" @click="open = !open"> <svg x-show="!open" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M4 6h16M4 12h16M4 18h16"></path> </svg> <svg x-show="open" x-cloak class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"> <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path> </svg> </button> </div> </div> </div> <!-- Mobile Navigation --> <div x-show="open" x-cloak x-transition:enter="transition ease-out duration-200" x-transition:enter-start="opacity-0 -translate-y-2" x-transition:enter-end="opacity-100 translate-y-0" x-transition:leave="transition ease-in duration-150" x-transition:leave-start="opacity-100 translate-y-0" x-transition:leave-end="opacity-0 -translate-y-2" class="border-t border-op-line bg-op-paper lg:hidden"> <nav class="container-fusion space-y-1 py-4" aria-label="Mobile"> ${displayNav.map((link) => {
    const active = isActive(link.href);
    const hasChildren = !!(link.children && link.children.length > 0);
    return renderTemplate`<div x-data="{ sub: false }"> <a${addAttribute(link.href, "href")}${spreadAttributes(hxAttrs(link.href))} @click="open = false"${addAttribute([
      "flex items-center justify-between rounded-md px-3 py-2 text-[0.9rem] transition-colors",
      active ? "bg-op-line/40 font-medium text-op-ink" : "text-op-muted hover:bg-op-line/30 hover:text-op-ink"
    ], "class:list")}> <span${addAttribute(navTranslationKey(link.href), "data-i18n")}>${link.label}</span> ${hasChildren && renderTemplate`<svg class="h-3.5 w-3.5 text-op-muted transition-transform duration-200" :class="sub && 'rotate-180'" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" aria-hidden="true" @click.stop.prevent="sub = !sub"> <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7"></path> </svg>`} </a> ${hasChildren && renderTemplate`<div x-show="sub" x-cloak x-collapse class="ml-3 mt-1 space-y-1 border-l border-op-line pl-3"> ${link.children.map((child) => renderTemplate`<a${addAttribute(child.href, "href")}${spreadAttributes(hxAttrs(child.href))} @click="open = false"${addAttribute([
      "block rounded-md px-3 py-2 text-[0.85rem] transition-colors",
      child.active ? "text-op-link font-medium" : "text-op-muted hover:bg-op-line/30 hover:text-op-ink"
    ], "class:list")}> ${child.label} </a>`)} </div>`} </div>`;
  })} <!-- Language switcher — the desktop controls row only renders from md
           up, so phones never had a way to switch languages. It lives here in
           the menu, reachable on every screen below lg (tablets get it both
           in the header bar and here, which is harmless). --> <div class="flex items-center px-3 pt-3"> <!-- start-aligned: the button sits at the row's left in LTR (right in
             RTL), so the panel must open inward from the inline-start edge. --> ${renderComponent($$result, "LanguageSwitcher", $$LanguageSwitcher, { "align": "start" })} </div> <hr class="my-3 border-op-line"> <template x-if="!authed"> <div> <button type="button" @click="open = false; $dispatch('fusion:open-login')" class="btn-secondary mt-2 w-full"><span data-i18n="nav_login">Log In</span></button> <a href="/contact/" @click="open = false" class="btn-primary mt-2 w-full" data-i18n="nav_get_started">Get Started</a> </div> </template> <template x-if="authed"> <div> <div class="flex items-center gap-3 px-3 py-2"> <span class="inline-flex h-8 w-8 items-center justify-center rounded-full bg-op-link text-xs font-bold text-white" x-text="userInitial()"></span> <div> <p class="text-sm font-medium text-op-ink" x-text="user?.display"></p> <p class="text-xs text-op-muted" x-text="user?.email"></p> </div> </div> <a href="/profile/" @click="open = false" class="block rounded-md px-3 py-2 text-sm text-op-ink hover:bg-op-card"><span data-i18n="nav_profile">Profile</span></a> <template x-for="m in modules" :key="m.href"> <a :href="m.href" :data-fusion-module="m.plugin" @click="open = false" class="block rounded-md px-3 py-2 text-sm text-op-ink hover:bg-op-card" x-text="m.label"></a> </template> <a href="/accounts/email/" @click="open = false" class="block rounded-md px-3 py-2 text-sm text-op-ink hover:bg-op-card"><span data-i18n="profile_email_addresses">Email addresses</span></a> <a href="/accounts/password/change/" @click="open = false" class="block rounded-md px-3 py-2 text-sm text-op-ink hover:bg-op-card"><span data-i18n="profile_change_password">Change password</span></a> <a href="/accounts/2fa/" @click="open = false" class="block rounded-md px-3 py-2 text-sm text-op-ink hover:bg-op-card"><span data-i18n="profile_security_mfa">Security &amp; MFA</span></a> <button type="button" @click="open = false; logout()" class="mt-1 block w-full rounded-md px-3 py-2 text-left text-sm text-red-500 hover:bg-red-50"><span data-i18n="nav_sign_out">Sign out</span></button> </div> </template> </nav> </div> </header>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/layout/Header.astro", void 0);

var __freeze$3 = Object.freeze;
var __defProp$3 = Object.defineProperty;
var __template$3 = (cooked, raw) => __freeze$3(__defProp$3(cooked, "raw", { value: __freeze$3(cooked.slice()) }));
var _a$3;
const $$Astro$6 = createAstro("https://landing.custom-platform");
const $$Footer = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$6, $$props, $$slots);
  Astro2.self = $$Footer;
  const { siteName = "Custom Platforms", siteSettings } = Astro2.props;
  const year = (/* @__PURE__ */ new Date()).getFullYear();
  const fragmentRoutes = await cachedFragmentRoutes();
  const hxAttrs = (href) => htmxNavAttributes(href, {
    endpointFor: (path) => fragmentRoutes[path]?.endpoint ?? null
  }) ?? {};
  const apiBase = browserApiUrl;
  const footerGroups = siteSettings?.footer_link_groups?.length ? siteSettings.footer_link_groups : [
    { title: "Platform", links: [{ label: "Benefits", url: "/services/benefits/" }, { label: "Services", url: "/services/" }, { label: "Tools", url: "/products/" }, { label: "Pricing", url: "/pricing/" }, { label: "Brand", url: "/brand/" }, { label: "About", url: "/about/" }] },
    { title: "Resources", links: [{ label: "Blog", url: "/blog/" }, { label: "FAQ", url: "/faq/" }, { label: "Privacy Policy", url: "/privacy/" }, { label: "Contact", url: "/contact/" }] },
    { title: "Community", links: [{ label: "Get Started", url: "/contact/" }, { label: "GitHub", url: "https://github.com/mammhoud" }, { label: "LinkedIn", url: "https://linkedin.com/in/mammhoud" }, { label: "Portfolio", url: "https://mammhoud.github.io" }] }
  ];
  return renderTemplate(_a$3 || (_a$3 = __template$3(["", '<footer class="doc-sheet border-t border-op-line bg-op-paper text-op-muted"> <div class="container-fusion py-14"> <div class="grid grid-cols-1 gap-10 lg:grid-cols-3"> <div class="lg:col-span-1"> <a href="/" class="mb-4 flex items-center gap-2.5"', '> <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-white ring-1 ring-black/5"> ', ' </span> <span class="font-display text-xl font-bold leading-none tracking-tight"> <span class="text-[#173B5C] dark:text-op-ink">structa</span><span class="text-[#F26A21]">.cloud</span> </span> </a> <p class="mb-4 text-sm">', "</p> <!-- Newsletter signup \u2014 Alpine fetch to the backend API. Subscribers are\n             persisted to the NewsletterSubscriber Wagtail snippet. The API base\n             is exposed on window via define:vars (Astro does not interpolate\n             template literals inside attribute strings). --> <script>(function(){", `
          window.__FUSION_NEWSLETTER_API = apiBase;
        })();<\/script> <div x-data="{
            api: window.__FUSION_NEWSLETTER_API || '',
            email: '',
            website: '',
            done: false,
            busy: false,
            error: '',
            async subscribe() {
              if (this.busy) return;
              this.email = this.email.trim();
              this.error = '';
              this.busy = true;
              try {
                const response = await fetch((this.api || window.location.origin) + '/api/newsletter/subscribe/', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ email: this.email, website: this.website }),
                });
                const data = await response.json().catch(() => ({}));
                if (response.ok && data.success) {
                  this.done = true;
                } else {
                  this.error = data.message || 'Could not subscribe. Try again.';
                }
              } catch (e) {
                this.error = 'Network error. Try again later.';
              } finally {
                this.busy = false;
              }
            }
          }"> <p class="mb-2 font-mono text-xs uppercase tracking-wider text-op-ink">Newsletter</p> <p id="footer-newsletter-hint" class="mb-3 text-sm">`, `</p> <template x-if="!done"> <form @submit.prevent="subscribe()" class="flex gap-2" :aria-busy="busy.toString()"> <!-- Honeypot: invisible to visitors, filled by bots. --> <div aria-hidden="true" style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0;"> <label for="footer-newsletter-website">Leave this field empty</label> <input id="footer-newsletter-website" type="text" x-model="website" tabindex="-1" autocomplete="off"> </div> <label for="footer-newsletter-email" class="sr-only">Email address</label> <input id="footer-newsletter-email" type="email" x-model="email" required autocomplete="email" inputmode="email" spellcheck="false" aria-describedby="footer-newsletter-hint footer-newsletter-status" :aria-invalid="error ? 'true' : 'false'" @input="error = ''" placeholder="you@example.com" class="min-w-0 flex-1 border-2 border-op-ink bg-op-paper px-3 py-2 text-sm text-op-ink placeholder:text-op-muted focus-visible:border-op-link focus-visible:outline-none"> <button type="submit" class="btn-primary !h-auto !px-4 !py-2 text-sm" :disabled="busy" :aria-busy="busy.toString()"> <span x-show="!busy">Subscribe</span> <span x-show="busy" x-cloak aria-hidden="true">\u2026</span> </button> </form> </template> <template x-if="done"> <div role="status"> <p class="font-mono text-xs text-op-live">\u2713 Subscribed. Welcome aboard.</p> <p class="mt-1 text-sm text-op-muted">The next issue goes to <span class="font-mono text-op-ink" x-text="email"></span>.</p> </div> </template> <p x-show="error" x-cloak id="footer-newsletter-status" role="alert" class="mt-2 text-xs text-red-500" x-text="error"></p> </div> </div> <div class="grid grid-cols-1 gap-8 sm:grid-cols-3 lg:col-span-2"> `, ' </div> </div> <div class="mt-12 border-t border-op-line pt-7 text-center"> <p class="font-mono text-xs uppercase">', "</p> ", ' <p class="mt-2 font-mono text-[0.65rem] uppercase tracking-wider text-op-muted"> <a href="https://github.com/mammhoud" class="hover:text-op-link">GitHub</a> <span class="mx-2 text-op-line" aria-hidden="true">|</span> <a href="https://linkedin.com/in/mammhoud" class="hover:text-op-link">LinkedIn</a> <span class="mx-2 text-op-line" aria-hidden="true">|</span> <a href="https://mammhoud.github.io" class="hover:text-op-link">Portfolio</a> </p> </div> </div> </footer>'])), maybeRenderHead(), addAttribute(siteName, "aria-label"), renderComponent($$result, "BrandMark", $$BrandMark, { "class": "h-8 w-8" }), siteSettings?.footer_description || "Full-stack engineering.", defineScriptVars({ apiBase }), siteSettings?.newsletter_prompt || "Product updates and engineering notes. No spam.", footerGroups.map((column) => renderTemplate`<div> <h3 class="mb-4 font-mono text-xs uppercase tracking-wider text-op-ink">${column.title}</h3> <ul class="space-y-2"> ${column.links.map((link) => renderTemplate`<li><a${addAttribute(link.url, "href")}${spreadAttributes(hxAttrs(link.url))} class="text-sm hover:text-op-link">${link.label}</a></li>`)} </ul> </div>`), siteSettings?.footer_copyright || `\xA9 ${year} ${siteName}`, siteSettings?.footer_text_secondary && renderTemplate`<p class="mt-2 font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">${siteSettings.footer_text_secondary}</p>`);
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/layout/Footer.astro", void 0);

const $$Astro$5 = createAstro("https://landing.custom-platform");
const $$CookieConsent = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$5, $$props, $$slots);
  Astro2.self = $$CookieConsent;
  const {
    message = "This site uses cookies only for essential functionality. Theme preference and HTMX navigation state. No tracking, no ads.",
    acceptLabel = "Accept",
    denyLabel = "Deny",
    privacyUrl = "/privacy/",
    privacyLabel = "Privacy policy"
  } = Astro2.props;
  return renderTemplate`${maybeRenderHead()}<div x-data="{
    visible: false,
    init() {
      // Sandbox-safe: in a sandboxed iframe (or private/blocked storage)
      // localStorage access throws SecurityError — never let that break
      // the banner. Without storage we show once per page load.
      let stored = null;
      try { stored = localStorage.getItem('cookie-consent'); } catch (e) {}
      if (!stored) this.visible = true;
    },
    accept() {
      try { localStorage.setItem('cookie-consent', 'accepted'); } catch (e) {}
      this.visible = false;
    },
    deny() {
      try { localStorage.setItem('cookie-consent', 'denied'); } catch (e) {}
      this.visible = false;
    },
  }" x-show="visible" x-transition:enter="transition ease-out duration-300" x-transition:enter-start="opacity-0 translate-y-4" x-transition:enter-end="opacity-100 translate-y-0" x-transition:leave="transition ease-in duration-200" x-transition:leave-start="opacity-100 translate-y-0" x-transition:leave-end="opacity-0 translate-y-4" x-cloak class="fixed bottom-4 left-4 right-4 z-50 mx-auto max-w-2xl rounded-xl border border-op-line bg-op-paper p-5 shadow-xl md:bottom-6" role="dialog" aria-label="Cookie consent"> <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"> <div class="flex-1"> <p class="text-sm leading-relaxed text-op-muted"> ${message} ${" "} <a${addAttribute(privacyUrl, "href")} class="font-medium text-op-link underline underline-offset-2 hover:text-op-ink transition-colors"> ${privacyLabel} </a> </p> <p class="mt-1.5 font-mono text-[0.62rem] uppercase tracking-[0.14em] text-op-muted">
accepting sets no tracking · denying keeps the site fully functional
</p> </div> <div class="flex shrink-0 items-center gap-2"> <button type="button" @click="deny()" class="btn-secondary !h-9 !px-4 !py-0 text-xs"> ${denyLabel} </button> <button type="button" @click="accept()" class="btn-primary !h-9 !px-4 !py-0 text-xs"> ${acceptLabel} </button> </div> </div> </div>`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/CookieConsent.astro", void 0);

var __freeze$2 = Object.freeze;
var __defProp$2 = Object.defineProperty;
var __template$2 = (cooked, raw) => __freeze$2(__defProp$2(cooked, "raw", { value: __freeze$2(raw || cooked.slice()) }));
var _a$2;
const $$Astro$4 = createAstro("https://landing.custom-platform");
const $$LoginModal = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$4, $$props, $$slots);
  Astro2.self = $$LoginModal;
  const apiBase = browserApiUrl.replace(/\/$/, "");
  const loginUrl = browserEndpoint("/api/auth/browser/v1/auth/login");
  const mfaAuthUrl = browserEndpoint("/api/auth/browser/v1/auth/2fa/authenticate");
  const sessionUrl = browserEndpoint("/api/auth/browser/v1/auth/session");
  const logoutUrl = browserEndpoint("/api/auth/browser/v1/auth/session");
  const iconMap = {
    github: "M12 2C6.48 2 2 6.58 2 12.2c0 4.5 2.87 8.32 6.84 9.67.5.1.68-.22.68-.49v-1.7c-2.78.62-3.37-1.37-3.37-1.37-.45-1.18-1.11-1.5-1.11-1.5-.91-.63.07-.62.07-.62 1 .07 1.53 1.06 1.53 1.06.9 1.57 2.36 1.12 2.94.85.09-.66.35-1.12.64-1.37-2.22-.26-4.56-1.14-4.56-5.06 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.7 0 0 .84-.28 2.75 1.05a9.36 9.36 0 0 1 5 0c1.91-1.33 2.75-1.05 2.75-1.05.55 1.4.2 2.44.1 2.7.64.72 1.03 1.63 1.03 2.75 0 3.93-2.34 4.8-4.57 5.05.36.32.68.94.68 1.9v2.82c0 .27.18.6.69.49A10.22 10.22 0 0 0 22 12.2C22 6.58 17.52 2 12 2z",
    google: "M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
  };
  const providersJson = JSON.stringify([]);
  const iconMapJson = JSON.stringify(iconMap);
  return renderTemplate(_a$2 || (_a$2 = __template$2(["<!-- API endpoints + providers are injected as window globals via define:vars\n     (Astro does NOT interpolate ${...} inside quoted attribute strings, so the\n     Alpine x-data below reads them at runtime instead). --><script>(function(){", "\n  window.__FUSION_AUTH = {\n    login: loginUrl,\n    mfaAuthenticate: mfaAuthUrl,\n    session: sessionUrl,\n    logout: logoutUrl,\n    apiBase: apiBase,\n    providers: JSON.parse(providersJson),\n    icons: JSON.parse(iconMapJson),\n  };\n})();<\/script> ", `<div x-data="loginModal()" x-show="open" @keydown.escape.window="open = false" @fusion:open-login.window="open = true" id="login-modal" class="login-modal fixed inset-0 z-50 flex items-center justify-center bg-op-ink/50 p-4 backdrop-blur-sm hidden dialog-backdrop" data-modal="login" x-init="
    if (window.__FUSION_AUTH) {
      this.providers = window.__FUSION_AUTH.providers || [];
    }
    const loadProviders = async () => {
      try {
        const base = window.__FUSION_AUTH?.apiBase || '';
        const res = await fetch(base + '/apis/auth/social-providers/', { credentials: 'include', headers: { Accept: 'application/json' } });
        if (res.ok) {
          const data = await res.json();
          this.providers = (data?.providers || []).map((p) => ({ id: p.id, label: p.name || p.id, name: p.name || p.id }));
        }
      } catch (e) {}
    };
    loadProviders();
    // Alpine magics are bare identifiers inside an x-data expression
    // (\`$watch\`, \`$el\`, \u2026) \u2014 \`this.$watch\` is undefined there and throws,
    // which kills every earlier statement in this init block.
    $watch('open', (v) => { if (v) loadProviders(); });
    // \`hidden\` is only the pre-Alpine FOUC guard; from here x-show owns it.
    $el.classList.remove('hidden');
  "> <!-- Trigger: the header wires its Log In button to this via the
       fusion:open-login window event (Alpine $dispatch bubbles to window). --> <!-- Backdrop + dialog \u2014 pre-hidden with inline display:none to prevent FOUC
       before Alpine initializes. x-show toggles it once Alpine is ready. --> <div data-testid="login-dialog" class="fixed inset-0 z-[80] flex items-center justify-center p-4" role="dialog" aria-modal="true" aria-label="Sign in" @click.self="open = false"> <div class="w-full max-w-md rounded-2xl border border-op-line bg-op-paper p-7 shadow-2xl"> <div class="mb-6 flex items-start justify-between"> <div> <p class="tag-marker mb-1">account</p> <h2 class="font-display text-2xl font-bold tracking-tight text-op-ink">Sign in</h2> <p class="mt-1 text-sm text-op-muted">django-allauth headless \xB7 the AHA stack, no SPA</p> </div> <button type="button" @click="open = false" class="rounded-md p-2 text-op-muted transition-colors hover:bg-op-line/40 hover:text-op-ink" aria-label="Close" data-testid="login-modal-close"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path></svg> </button> </div> <!-- Social providers (shown when configured) --> <div x-show="providers.length" class="mb-5 grid grid-cols-2 gap-3"> <template x-for="p in providers" :key="p.id"> <button type="button" @click="social(p.id)" class="flex items-center justify-center gap-2 rounded-lg border border-op-line bg-op-card px-4 py-2.5 text-sm font-medium text-op-ink transition-colors hover:border-op-link/50 hover:text-op-link"> <svg class="h-4 w-4" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path :d="window.__FUSION_AUTH?.icons?.[p.id] || ''"></path></svg> <span x-text="p.name || p.label || p.id"></span> </button> </template> </div> <div class="mb-5 flex items-center gap-3 text-xs uppercase tracking-wider text-op-muted"> <span class="h-px flex-1 bg-op-line"></span>or email
<span class="h-px flex-1 bg-op-line"></span> </div> <!-- Email/password form --> <form x-show="!mfa" @submit.prevent="submit()" class="space-y-4 login-form"> <div> <label for="login-email" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Email
</label> <input id="login-email" type="email" required autocomplete="email" x-model="email" class="input-field" placeholder="you@example.com"> </div> <div> <label for="login-password" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Password
</label> <input id="login-password" type="password" required autocomplete="current-password" x-model="password" class="input-field" placeholder="\u2022\u2022\u2022\u2022\u2022\u2022\u2022\u2022"> </div> <p x-show="error" x-cloak x-transition class="text-sm font-medium text-red-500" role="alert" x-text="error"></p> <button type="submit" class="btn-primary w-full" :disabled="loading" data-testid="login-submit"> <span x-show="!loading">Sign in</span> <span x-show="loading" x-cloak>Signing in\u2026</span> </button> </form> <!-- MFA (TOTP) challenge --> <div x-show="mfa" x-cloak class="space-y-4"> <p class="text-sm text-op-muted">Enter the code from your authenticator app.</p> <form @submit.prevent="submitMfa()" class="space-y-4"> <div> <label for="login-mfa-code" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Verification code
</label> <input id="login-mfa-code" type="text" inputmode="numeric" autocomplete="one-time-code" required x-model="mfaCode" class="input-field" placeholder="123456"> </div> <p x-show="error" x-cloak x-transition class="text-sm font-medium text-red-500" role="alert" x-text="error"></p> <button type="submit" class="btn-primary w-full" :disabled="mfaLoading"> <span x-show="!mfaLoading">Verify</span> <span x-show="mfaLoading" x-cloak>Verifying\u2026</span> </button> <button type="button" @click="cancelMfa()" class="w-full text-xs text-op-muted hover:text-op-ink">Back</button> </form> </div> <p class="mt-5 text-center text-xs text-op-muted">
New here?
<a href="/accounts/signup/" class="font-medium text-op-link hover:text-op-ink">Create an account</a> <span class="mx-2 text-op-line" aria-hidden="true">|</span> <a href="/accounts/password/reset/" class="font-medium text-op-link hover:text-op-ink">Forgot password?</a> </p> </div> </div> </div> <script>
  // Keep a second path open for the shared-checkout flow: the checkout island
  // dispatches \`fusion:open-login\` when the visitor hits the auth wall, and the
  // modal subscribes from window. If Alpine hasn't wired \`@fusion:open-login\`
  // yet on a slow parse, the programmatic open below is the fallback.
  document.addEventListener('fusion:open-login', () => {
    const modal = document.getElementById('login-modal');
    if (!modal) return;
    if (modal._x && typeof modal._x.context === 'function') {
      try { modal._x.context().open = true; } catch (e) {}
    } else {
      modal.classList.remove('hidden');
      modal.style.display = 'flex';
    }
  });
  document.addEventListener('fusion:close-login', () => {
    const modal = document.getElementById('login-modal');
    if (!modal) return;
    if (modal._x && typeof modal._x.context === 'function') {
      try { modal._x.context().open = false; } catch (e) {}
    } else {
      modal.classList.add('hidden');
      modal.style.display = 'none';
    }
  });
<\/script>`], ["<!-- API endpoints + providers are injected as window globals via define:vars\n     (Astro does NOT interpolate \\${...} inside quoted attribute strings, so the\n     Alpine x-data below reads them at runtime instead). --><script>(function(){", "\n  window.__FUSION_AUTH = {\n    login: loginUrl,\n    mfaAuthenticate: mfaAuthUrl,\n    session: sessionUrl,\n    logout: logoutUrl,\n    apiBase: apiBase,\n    providers: JSON.parse(providersJson),\n    icons: JSON.parse(iconMapJson),\n  };\n})();<\/script> ", `<div x-data="loginModal()" x-show="open" @keydown.escape.window="open = false" @fusion:open-login.window="open = true" id="login-modal" class="login-modal fixed inset-0 z-50 flex items-center justify-center bg-op-ink/50 p-4 backdrop-blur-sm hidden dialog-backdrop" data-modal="login" x-init="
    if (window.__FUSION_AUTH) {
      this.providers = window.__FUSION_AUTH.providers || [];
    }
    const loadProviders = async () => {
      try {
        const base = window.__FUSION_AUTH?.apiBase || '';
        const res = await fetch(base + '/apis/auth/social-providers/', { credentials: 'include', headers: { Accept: 'application/json' } });
        if (res.ok) {
          const data = await res.json();
          this.providers = (data?.providers || []).map((p) => ({ id: p.id, label: p.name || p.id, name: p.name || p.id }));
        }
      } catch (e) {}
    };
    loadProviders();
    // Alpine magics are bare identifiers inside an x-data expression
    // (\\\`$watch\\\`, \\\`$el\\\`, \u2026) \u2014 \\\`this.$watch\\\` is undefined there and throws,
    // which kills every earlier statement in this init block.
    $watch('open', (v) => { if (v) loadProviders(); });
    // \\\`hidden\\\` is only the pre-Alpine FOUC guard; from here x-show owns it.
    $el.classList.remove('hidden');
  "> <!-- Trigger: the header wires its Log In button to this via the
       fusion:open-login window event (Alpine $dispatch bubbles to window). --> <!-- Backdrop + dialog \u2014 pre-hidden with inline display:none to prevent FOUC
       before Alpine initializes. x-show toggles it once Alpine is ready. --> <div data-testid="login-dialog" class="fixed inset-0 z-[80] flex items-center justify-center p-4" role="dialog" aria-modal="true" aria-label="Sign in" @click.self="open = false"> <div class="w-full max-w-md rounded-2xl border border-op-line bg-op-paper p-7 shadow-2xl"> <div class="mb-6 flex items-start justify-between"> <div> <p class="tag-marker mb-1">account</p> <h2 class="font-display text-2xl font-bold tracking-tight text-op-ink">Sign in</h2> <p class="mt-1 text-sm text-op-muted">django-allauth headless \xB7 the AHA stack, no SPA</p> </div> <button type="button" @click="open = false" class="rounded-md p-2 text-op-muted transition-colors hover:bg-op-line/40 hover:text-op-ink" aria-label="Close" data-testid="login-modal-close"> <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"></path></svg> </button> </div> <!-- Social providers (shown when configured) --> <div x-show="providers.length" class="mb-5 grid grid-cols-2 gap-3"> <template x-for="p in providers" :key="p.id"> <button type="button" @click="social(p.id)" class="flex items-center justify-center gap-2 rounded-lg border border-op-line bg-op-card px-4 py-2.5 text-sm font-medium text-op-ink transition-colors hover:border-op-link/50 hover:text-op-link"> <svg class="h-4 w-4" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path :d="window.__FUSION_AUTH?.icons?.[p.id] || ''"></path></svg> <span x-text="p.name || p.label || p.id"></span> </button> </template> </div> <div class="mb-5 flex items-center gap-3 text-xs uppercase tracking-wider text-op-muted"> <span class="h-px flex-1 bg-op-line"></span>or email
<span class="h-px flex-1 bg-op-line"></span> </div> <!-- Email/password form --> <form x-show="!mfa" @submit.prevent="submit()" class="space-y-4 login-form"> <div> <label for="login-email" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Email
</label> <input id="login-email" type="email" required autocomplete="email" x-model="email" class="input-field" placeholder="you@example.com"> </div> <div> <label for="login-password" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Password
</label> <input id="login-password" type="password" required autocomplete="current-password" x-model="password" class="input-field" placeholder="\u2022\u2022\u2022\u2022\u2022\u2022\u2022\u2022"> </div> <p x-show="error" x-cloak x-transition class="text-sm font-medium text-red-500" role="alert" x-text="error"></p> <button type="submit" class="btn-primary w-full" :disabled="loading" data-testid="login-submit"> <span x-show="!loading">Sign in</span> <span x-show="loading" x-cloak>Signing in\u2026</span> </button> </form> <!-- MFA (TOTP) challenge --> <div x-show="mfa" x-cloak class="space-y-4"> <p class="text-sm text-op-muted">Enter the code from your authenticator app.</p> <form @submit.prevent="submitMfa()" class="space-y-4"> <div> <label for="login-mfa-code" class="mb-1.5 block font-mono text-[0.65rem] uppercase tracking-wider text-op-muted">
Verification code
</label> <input id="login-mfa-code" type="text" inputmode="numeric" autocomplete="one-time-code" required x-model="mfaCode" class="input-field" placeholder="123456"> </div> <p x-show="error" x-cloak x-transition class="text-sm font-medium text-red-500" role="alert" x-text="error"></p> <button type="submit" class="btn-primary w-full" :disabled="mfaLoading"> <span x-show="!mfaLoading">Verify</span> <span x-show="mfaLoading" x-cloak>Verifying\u2026</span> </button> <button type="button" @click="cancelMfa()" class="w-full text-xs text-op-muted hover:text-op-ink">Back</button> </form> </div> <p class="mt-5 text-center text-xs text-op-muted">
New here?
<a href="/accounts/signup/" class="font-medium text-op-link hover:text-op-ink">Create an account</a> <span class="mx-2 text-op-line" aria-hidden="true">|</span> <a href="/accounts/password/reset/" class="font-medium text-op-link hover:text-op-ink">Forgot password?</a> </p> </div> </div> </div> <script>
  // Keep a second path open for the shared-checkout flow: the checkout island
  // dispatches \\\`fusion:open-login\\\` when the visitor hits the auth wall, and the
  // modal subscribes from window. If Alpine hasn't wired \\\`@fusion:open-login\\\`
  // yet on a slow parse, the programmatic open below is the fallback.
  document.addEventListener('fusion:open-login', () => {
    const modal = document.getElementById('login-modal');
    if (!modal) return;
    if (modal._x && typeof modal._x.context === 'function') {
      try { modal._x.context().open = true; } catch (e) {}
    } else {
      modal.classList.remove('hidden');
      modal.style.display = 'flex';
    }
  });
  document.addEventListener('fusion:close-login', () => {
    const modal = document.getElementById('login-modal');
    if (!modal) return;
    if (modal._x && typeof modal._x.context === 'function') {
      try { modal._x.context().open = false; } catch (e) {}
    } else {
      modal.classList.add('hidden');
      modal.style.display = 'none';
    }
  });
<\/script>`])), defineScriptVars({ loginUrl, mfaAuthUrl, sessionUrl, logoutUrl, apiBase, providersJson, iconMapJson }), maybeRenderHead());
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/LoginModal.astro", void 0);

const brandModalHtml = "<!--\nfusion/includes/brand_modal.html — the brandkit story modal, ONE source of\ntruth for both render roads so they can never drift.\n\n  * Django road — included from a project base template\n    (precis-landing pages/base.html); the template engine emits it verbatim.\n  * Astro road  — imported as raw HTML (Vite ?raw, @fusion-templates alias)\n    by components/ui/BrandModal.astro and injected with set:html. Because\n    the content is never compiled by Astro, the backslash-quote escapes in\n    the marks script survive untouched (the exact problem that originally\n    forced marks OUT of an x-data attribute and into window.__FUSION_MARKS).\n\nIMPORTANT: this file is rendered by BOTH engines. Do not add Django template\ntags here — Django would execute them (even inside this comment) and Astro\nwould emit them literally. Keep the file pure HTML + JS.\n\nTrigger contract (works on BOTH roads, no Alpine scope needed):\n  - any element with data-open-brand=\"<slug>\" opens the modal (delegated\n    click handler in the script below), and\n  - the fusion:open-brand window event with detail.slug also opens it.\n\nBoard data comes from GET /apis/brand/ (derived from the catalog + BRAND_SPEC\non the backend), so page + modal + /brand/ can never drift. The fetch honours\nwindow.__FUSION_BRAND_URL (set by the Astro road from its env-aware\nbrowserEndpoint(); the Django road is same-origin and falls back to\n'/apis/brand/'). BrandPage.display_mode (page / modal / both) decides whether\nthe \"Full brand page\" link is offered.\n\nMarkup note: inline hsl(var(--fu-*)) styles are used deliberately — the\nAstro road cannot rely on Tailwind scanning a partial that lives in\nlibs/django-fusion, and the --fu-* design tokens are identical on both roads.\n-->\n<div\n  x-data=\"{\n    open: false,\n    loading: false,\n    boards: [],\n    board: null,\n    marks: window.__FUSION_MARKS || {},\n    async openBoard(slug) {\n      if (!slug) return;\n      this.open = true;\n      this.loading = true;\n      this.board = null;\n      try {\n        if (!this.boards.length) {\n          const res = await fetch(window.__FUSION_BRAND_URL || '/apis/brand/');\n          const data = await res.json();\n          this.boards = data.boards || [];\n        }\n        this.board = this.boards.find(function (b) { return b.slug === slug; }) || null;\n      } catch (e) {\n        this.board = null;\n      } finally {\n        this.loading = false;\n      }\n    },\n    close() { this.open = false; },\n    rgbToHex(rgb) {\n      var m = /rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/.exec(rgb || '');\n      if (!m) return null;\n      return '#' + m.slice(1, 4).map(function (n) { return parseInt(n, 10).toString(16).padStart(2, '0'); }).join('').toUpperCase();\n    },\n    // Resolve every palette chip's live background colour to a hex and write\n    // it under the token label — designers can grab real colour codes. Runs\n    // via x-effect keyed on the board; the data-resolved guard keeps it a\n    // one-shot per chip (theme toggles re-resolve when the colour changes).\n    resolveHexes(board) {\n      if (!board) return;\n      var self = this;\n      this.$nextTick(function () {\n        self.$root.querySelectorAll('[data-swatch-hex]').forEach(function (label) {\n          var wrapper = label.parentElement;\n          var chip = wrapper ? wrapper.querySelector('[data-swatch-chip]') : null;\n          if (!chip) return;\n          var hex = self.rgbToHex(getComputedStyle(chip).backgroundColor);\n          if (!hex) return;\n          if (label.dataset.resolved === '1' && label.textContent === hex) return;\n          label.textContent = hex;\n          label.dataset.resolved = '1';\n          label.title = 'Copy ' + hex;\n        });\n      });\n    },\n    // Click-to-copy on the resolved hex — flashes 'copied', restores after a beat.\n    async copyHex(e) {\n      var label = e.currentTarget;\n      var hex = (label.textContent || '').trim();\n      if (!/^#[0-9A-F]{6}$/i.test(hex)) return;\n      try {\n        await navigator.clipboard.writeText(hex);\n      } catch (err) {\n        // Non-secure context fallback — a hidden textarea + execCommand.\n        var ta = document.createElement('textarea');\n        ta.value = hex;\n        ta.style.position = 'fixed';\n        ta.style.opacity = '0';\n        document.body.appendChild(ta);\n        ta.select();\n        try { document.execCommand('copy'); } catch (e2) { /* no-op */ }\n        ta.remove();\n      }\n      label.textContent = 'copied';\n      label.dataset.resolved = '1';\n      setTimeout(function () { label.textContent = hex; }, 900);\n    },\n  }\"\n  @keydown.escape.window=\"open = false\"\n  @fusion:open-brand.window=\"openBoard($event.detail.slug)\"\n>\n  <div\n    x-show=\"open\"\n    x-cloak\n    style=\"display:none;position:fixed;inset:0;z-index:85;background:rgba(0,0,0,.5);padding:1rem;backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);\"\n    x-transition.opacity\n    class=\"flex items-center justify-center\"\n    role=\"dialog\"\n    aria-modal=\"true\"\n    aria-label=\"Brand\"\n    @click.self=\"open = false\"\n  >\n    <div style=\"width:100%;max-width:34rem;max-height:85dvh;overflow-y:auto;border:1px solid hsl(var(--fu-border));border-radius:1rem;background:hsl(var(--fu-card));box-shadow:0 25px 60px rgba(0,0,0,.25);\">\n      <div x-show=\"loading\" x-cloak style=\"padding:3rem;text-align:center;font-family:'JetBrains Mono',monospace;font-size:.7rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\">loading brand…</div>\n\n      <template x-if=\"!loading && board\">\n        <div>\n          <!-- Lockup -->\n          <div style=\"display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1.5rem;border-bottom:1px solid hsl(var(--fu-border));\">\n            <div style=\"display:flex;align-items:center;gap:.9rem;\">\n              <span class=\"product-logo\" :data-brand=\"(board.brand || 'formints').toLowerCase()\" style=\"width:2.75rem;height:2.75rem;\">\n                <svg viewBox=\"0 0 32 32\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\" x-html=\"marks[board.mark] || marks['orbit']\"></svg>\n              </span>\n              <div>\n                <p class=\"tag-marker\" style=\"margin:0 0 .2rem;\">brand · identity</p>\n                <h2 style=\"margin:0;font-family:'Bricolage Grotesque',sans-serif;font-size:1.35rem;font-weight:700;color:hsl(var(--fu-ink));\" x-text=\"board.name\"></h2>\n                <p style=\"margin:.15rem 0 0;font-family:'JetBrains Mono',monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\" x-text=\"board.role\"></p>\n              </div>\n            </div>\n            <button type=\"button\" @click=\"close()\" aria-label=\"Close\" style=\"background:none;border:none;cursor:pointer;color:hsl(var(--fu-muted));padding:.35rem;\">\n              <svg width=\"20\" height=\"20\" fill=\"none\" viewBox=\"0 0 24 24\" stroke=\"currentColor\" stroke-width=\"2\"><path stroke-linecap=\"round\" stroke-linejoin=\"round\" d=\"M6 18L18 6M6 6l12 12\"/></svg>\n            </button>\n          </div>\n\n          <!-- Construction geometry on the blueprint grid -->\n          <div style=\"position:relative;display:grid;place-items:center;min-height:10rem;background-image:linear-gradient(hsl(var(--fu-border) / .55) 1px,transparent 1px),linear-gradient(90deg,hsl(var(--fu-border) / .55) 1px,transparent 1px);background-size:1rem 1rem;\">\n            <div style=\"position:absolute;top:50%;left:0;right:0;height:1px;background:hsl(var(--fu-border));\"></div>\n            <div style=\"position:absolute;left:50%;top:0;bottom:0;width:1px;background:hsl(var(--fu-border));\"></div>\n            <div style=\"position:relative;z-index:1;box-shadow:0 0 0 6px hsl(var(--fu-card));border-radius:1rem;\">\n              <span class=\"product-logo\" :data-brand=\"(board.brand || 'formints').toLowerCase()\" style=\"width:3.5rem;height:3.5rem;\">\n                <svg viewBox=\"0 0 32 32\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.8\" aria-hidden=\"true\" x-html=\"marks[board.mark] || marks['orbit']\"></svg>\n              </span>\n            </div>\n          </div>\n\n          <!-- The brand story -->\n          <div style=\"padding:1.5rem;\">\n            <p style=\"font-family:'Bricolage Grotesque',sans-serif;font-size:1.05rem;font-weight:600;line-height:1.35;margin:0 0 1.25rem;color:hsl(var(--fu-ink));\" x-text=\"board.essence\"></p>\n            <div style=\"display:grid;gap:.75rem;font-size:.8rem;\">\n              <div style=\"display:flex;gap:.75rem;align-items:baseline;\">\n                <span style=\"flex:none;width:5.5rem;font-family:'JetBrains Mono',monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\">metaphor</span>\n                <span style=\"color:hsl(var(--fu-ink) / .85);\" x-text=\"board.metaphor\"></span>\n              </div>\n              <div style=\"display:flex;gap:.75rem;align-items:baseline;\">\n                <span style=\"flex:none;width:5.5rem;font-family:'JetBrains Mono',monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\">construction</span>\n                <span style=\"color:hsl(var(--fu-ink) / .85);\" x-text=\"board.construction\"></span>\n              </div>\n              <div style=\"display:flex;gap:.75rem;align-items:baseline;\">\n                <span style=\"flex:none;width:5.5rem;font-family:'JetBrains Mono',monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\">voice</span>\n                <span style=\"color:hsl(var(--fu-ink) / .85);\" x-text=\"board.voice\"></span>\n              </div>\n              <div style=\"display:flex;gap:.75rem;align-items:center;\">\n                <span style=\"flex:none;width:5.5rem;font-family:'JetBrains Mono',monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));\">palette</span>\n                <div style=\"display:grid;grid-template-columns:repeat(5,1fr);gap:.4rem;width:100%;\" x-effect=\"resolveHexes(board)\">\n                  <template x-for=\"(swatch, i) in (board.swatches || [])\" :key=\"i\">\n                    <div style=\"display:flex;flex-direction:column;gap:.2rem;min-width:0;\" :title=\"swatch.token\">\n                      <div data-swatch-chip style=\"aspect-ratio:1;border-radius:.375rem;border:1px solid hsl(var(--fu-border));\" :style=\"swatch.style\"></div>\n                      <span style=\"overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center;font-family:'JetBrains Mono',monospace;font-size:.55rem;text-transform:uppercase;letter-spacing:.08em;color:hsl(var(--fu-muted));\" x-text=\"swatch.token\"></span>\n                      <span data-swatch-hex x-cloak x-show=\"!/^#[0-9a-fA-F]{6}$/.test(swatch.token || '')\" @click=\"copyHex($event)\" role=\"button\" tabindex=\"0\" title=\"Copy colour\" style=\"cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center;font-family:'JetBrains Mono',monospace;font-size:.5rem;color:hsl(var(--fu-link) / .8);transition:color .2s;\"></span>\n                    </div>\n                  </template>\n                </div>\n              </div>\n            </div>\n            <div style=\"display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.25rem;border-top:1px solid hsl(var(--fu-border));padding-top:1rem;\">\n              <a :href=\"board.href || '/products/'\" style=\"font-family:'JetBrains Mono',monospace;font-size:.7rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-link));text-decoration:none;\">See the product →</a>\n              <a href=\"/brand/\" style=\"font-family:'JetBrains Mono',monospace;font-size:.7rem;text-transform:uppercase;letter-spacing:.14em;color:hsl(var(--fu-muted));text-decoration:none;\">Full brand page →</a>\n            </div>\n          </div>\n        </div>\n      </template>\n\n      <div x-show=\"!loading && !board\" x-cloak style=\"padding:3rem;text-align:center;font-size:.8rem;color:hsl(var(--fu-muted));\">No brand data for this product yet.</div>\n    </div>\n  </div>\n</div>\n\n<script>\n  // Brand glyphs per mark style — plain JS so backslash escapes survive on\n  // both roads (the partial is never compiled by Astro). Mirrors\n  // content/blocks/product_logo.html / ProductLogo.astro.\n  window.__FUSION_MARKS = {\n    crest: '<path d=\\'M16 2.5l11.5 4v9.5c0 6.8-4.9 11.6-11.5 13.5C9.4 27.6 4.5 22.8 4.5 16.5V6.5L16 2.5z\\' stroke-linejoin=\\'round\\'/><path d=\\'M9.5 19.5h13\\' stroke-linecap=\\'round\\'/><path d=\\'M11.8 14.8l2.9 2.9 5.8-6.3\\' stroke-linecap=\\'round\\' stroke-linejoin=\\'round\\'/>',\n    ribbon: '<path d=\\'M4 8.5h24v7.5a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V8.5z\\' stroke-linejoin=\\'round\\'/><path d=\\'M10.5 19.5l2.4 4.5M16 19.5v4.5M21.5 19.5l-2.4 4.5\\' stroke-linecap=\\'round\\' stroke-linejoin=\\'round\\'/><path d=\\'M12.5 12.5l2.6 2.6 5-5.4M15.1 15.1V9\\' stroke-linecap=\\'round\\' stroke-linejoin=\\'round\\'/>',\n    isometric: '<path d=\\'M16 3l11 6v14L16 29 5 23V9l11-6z\\' stroke-linejoin=\\'round\\'/><path d=\\'M5 9l11 6 11-6M16 15v14\\' stroke-linejoin=\\'round\\'/><path d=\\'M16 10.5l5.8 3.2v6.6L16 23.5l-5.8-3.2v-6.6l5.8-3.2z\\' stroke-linejoin=\\'round\\'/><path d=\\'M10.2 13.7l5.8 3.2 5.8-3.2M16 16.9v6.6\\' stroke-linejoin=\\'round\\'/>',\n    orbit: '<circle cx=\\'16\\' cy=\\'16\\' r=\\'2.6\\' fill=\\'currentColor\\' stroke=\\'none\\'/><ellipse cx=\\'16\\' cy=\\'16\\' rx=\\'10.5\\' ry=\\'4.2\\' transform=\\'rotate(-24 16 16)\\' stroke-linejoin=\\'round\\'/><ellipse cx=\\'16\\' cy=\\'16\\' rx=\\'10.5\\' ry=\\'4.2\\' transform=\\'rotate(24 16 16)\\' stroke-linejoin=\\'round\\'/><circle cx=\\'25.2\\' cy=\\'12.4\\' r=\\'1.4\\' fill=\\'currentColor\\' stroke=\\'none\\'/>',\n    ascent: '<path d=\\'M4 26h7v-7h7v-7h7\\' stroke-linecap=\\'round\\' stroke-linejoin=\\'round\\'/><path d=\\'M24.8 12.2l2.4 2.4 4-4.4\\' stroke-linecap=\\'round\\' stroke-linejoin=\\'round\\'/><path d=\\'M4 6v20\\' stroke-linecap=\\'round\\'/>',\n    research: '<circle cx=\\'16\\' cy=\\'16\\' r=\\'9\\'/><path d=\\'M16 7v18M7 16h18\\' stroke-linecap=\\'round\\'/><circle cx=\\'16\\' cy=\\'16\\' r=\\'2.5\\' fill=\\'currentColor\\' stroke=\\'none\\'/>',\n  };\n  // Delegated trigger — any [data-open-brand=\"<slug>\"] element (product\n  // lockups, cards, tooltips) opens the brand modal without needing an Alpine\n  // scope. Mirrors the shared contract on both roads; preventDefault stops\n  // card anchors from navigating. One listener per document — the partial is\n  // included once per page on each road.\n  document.addEventListener('click', function (e) {\n    var t = e.target && e.target.closest ? e.target.closest('[data-open-brand]') : null;\n    if (t) {\n      e.preventDefault();\n      window.dispatchEvent(new CustomEvent('fusion:open-brand', {\n        detail: { slug: t.getAttribute('data-open-brand') },\n      }));\n    }\n  });\n</script>\n";

var __freeze$1 = Object.freeze;
var __defProp$1 = Object.defineProperty;
var __template$1 = (cooked, raw) => __freeze$1(__defProp$1(cooked, "raw", { value: __freeze$1(cooked.slice()) }));
var _a$1;
const $$Astro$3 = createAstro("https://landing.custom-platform");
const $$BrandModal = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$3, $$props, $$slots);
  Astro2.self = $$BrandModal;
  const brandUrl = browserEndpoint("/apis/brand/");
  return renderTemplate(_a$1 || (_a$1 = __template$1(["", "<script>(function(){", "\n  window.__FUSION_BRAND_URL = brandUrl;\n})();<\/script>"])), renderComponent($$result, "Fragment", Fragment, {}, { "default": ($$result2) => renderTemplate`${unescapeHTML(brandModalHtml)}` }), defineScriptVars({ brandUrl }));
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/BrandModal.astro", void 0);

const $$Astro$2 = createAstro("https://landing.custom-platform");
const $$AssetPreload = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$2, $$props, $$slots);
  Astro2.self = $$AssetPreload;
  const { manifest } = Astro2.props;
  const top = manifest?.top ?? {};
  const preconnect = top.preconnect ?? manifest?.preconnect ?? [];
  const stylesheets = [...top.css ?? [], ...top.fonts ?? []].filter((url, index, urls) => urls.indexOf(url) === index);
  const scripts = manifest?.bottom?.js ?? [];
  const fontFiles = (top.fonts ?? []).filter((url) => /\.(woff2?|ttf|otf)(\?|$)/i.test(url));
  return renderTemplate`${preconnect.map((url) => renderTemplate`<link rel="preconnect"${addAttribute(url, "href")}${addAttribute(url.startsWith("https://"), "crossorigin")}>`)}${stylesheets.filter((url) => !fontFiles.includes(url)).map((url) => renderTemplate`<link rel="preload"${addAttribute(url, "href")} as="style">`)}${fontFiles.map((url) => renderTemplate`<link rel="preload"${addAttribute(url, "href")} as="font" type="font/woff2" crossorigin>`)}${scripts.map((url) => renderTemplate`<link rel="preload"${addAttribute(url, "href")} as="script">`)}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/AssetPreload.astro", void 0);

const $$Astro$1 = createAstro("https://landing.custom-platform");
const $$SkeletonBridge = createComponent(($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro$1, $$props, $$slots);
  Astro2.self = $$SkeletonBridge;
  return renderTemplate`${renderScript($$result, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/SkeletonBridge.astro?astro&type=script&index=0&lang.ts")}`;
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/components/ui/SkeletonBridge.astro", void 0);

const SITE = {"primary_domain":"custom-platform"};
const project = {
  SITE};

const data = project;
const siteConfig = data.SITE ?? { primary_domain: "custom-platform"};
const primaryDomain = siteConfig.primary_domain ?? "custom-platform";
const siteUrl = `https://${primaryDomain}`;
function absoluteUrl(path) {
  const normalized = path.startsWith("/") ? path : `/${path}`;
  return new URL(normalized, siteUrl).href;
}

var __freeze = Object.freeze;
var __defProp = Object.defineProperty;
var __template = (cooked, raw) => __freeze(__defProp(cooked, "raw", { value: __freeze(raw || cooked.slice()) }));
var _a, _b, _c, _d, _e;
const $$Astro = createAstro("https://landing.custom-platform");
const $$Layout = createComponent(async ($$result, $$props, $$slots) => {
  const Astro2 = $$result.createAstro($$Astro, $$props, $$slots);
  Astro2.self = $$Layout;
  const langDirs = Object.fromEntries(
    Object.entries(LANG_META).map(([code, meta]) => [code, meta.dir])
  );
  const {
    title = "",
    noindex = false,
    description = "",
    ogImage: ogImage$1 = ogImage,
    navItems,
    siteSettings,
    pageData = null,
    pageSlug = ""
  } = Astro2.props;
  let assetManifest = null;
  try {
    assetManifest = await cachedAssets();
  } catch {
  }
  const siteName = siteSettings?.site_name || fallbackSiteName;
  const banner = siteSettings?.footer_banner_enabled && siteSettings?.footer_banner_text ? {
    text: siteSettings.footer_banner_text,
    style: siteSettings.footer_banner_style || "info"
  } : null;
  const gtmId = siteSettings?.google_tag_manager_id || "";
  const ga4Id = siteSettings?.google_analytics_id || "";
  const analyticsProvider = siteSettings?.analytics_provider || "";
  const analyticsIds = {
    gtm: analyticsProvider === "gtm" || !!gtmId && analyticsProvider !== "ga4" ? gtmId : "",
    ga4: analyticsProvider === "ga4" ? ga4Id : analyticsProvider !== "gtm" ? ga4Id : ""
  };
  const pageTitle = title && title !== siteName ? `${title} \xB7 ${siteName}` : siteName;
  const canonical = new URL(Astro2.url.pathname, siteUrl).href;
  const contentSlug = pageSlug || "home";
  const renderMode = assetManifest ? {
    fusion_render_first: assetManifest.fusion_render_first,
    mode: assetManifest.fusion_render_first ? "fusion-render" : "data-api",
    content: { html: `/fragment/pages/${contentSlug}/`, data: `/apis/pages/${contentSlug}/` }
  } : null;
  JSON.stringify(T);
  const bridgeJson = JSON.stringify({
    siteSettings: siteSettings ?? null,
    navItems: navItems ?? [],
    pageData: pageData ?? null,
    pageSlug: pageSlug ?? "",
    renderMode: renderMode ?? null,
    assets: assetManifest ?? null
  }).replace(/</g, "\\u003c");
  return renderTemplate(_e || (_e = __template([`<!-- Server-rendered default matches the authored copy (English/LTR); the
     pre-paint language script below re-resolves lang/dir before first paint
     from ?lang= > django_language cookie > storage > browser, exactly like
     the Django road's request-scoped resolution. --><html lang="en" dir="ltr"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"`, ">", "<title>", '</title><meta name="title"', '><meta name="description"', '><link rel="canonical"', '><meta property="og:type" content="website"><meta property="og:url"', '><meta property="og:title"', '><meta property="og:description"', '><meta property="og:image"', '><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title"', '><meta name="twitter:description"', '><meta name="twitter:image"', ">", '<meta name="theme-color" content="#FCFCFA"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Public+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">', "", "", "", "<script>(function(){", `
      (function () {
        var root = document.documentElement;
        // Reveal motion is progressive enhancement: CSS keeps all content
        // visible unless JavaScript explicitly opts the document into motion.
        root.classList.add('js');
        // Reveal motion is enabled only after Alpine confirms that its
        // directives are available. Until then the server-rendered document
        // remains fully readable, including when enhancement fails to load.
        document.addEventListener('alpine:init', function () {
          root.classList.add('fusion-motion-ready');
        }, { once: true });
        var stored = null;
        try { stored = localStorage.getItem(THEME_STORAGE_KEY); } catch (e) {}
        var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        var dark = stored ? stored === 'dark' : prefersDark;
        root.classList.remove('light', 'dark');
        root.classList.add(dark ? 'dark' : 'light');
        var meta = document.querySelector('meta[name="theme-color"]');
        if (meta) meta.setAttribute('content', dark ? '#131312' : '#fcfcfa');
      })();
    })();<\/script><link rel="icon" type="image/svg+xml" href="/favicon.svg">`, "<!-- FOUC-free language + direction, resolved before first paint so an RTL\n         language never flashes LTR. This is the inlined twin of\n         ``resolveRequestLang()`` (src/lib/translations.ts) \u2014 one precedence\n         order for the whole road:\n\n           ?lang=  >  django_language cookie  >  sessionStorage/localStorage\n                                    >  navigator.language  >  English\n\n         The query param is what makes a language *shareable* (C7): the Astro\n         road ships as a static build, so it cannot vary a path per language,\n         but it can answer a request-scoped language the same way the Django\n         road does. The direction map derives from LANG_META (one catalog), so\n         adding a language or flipping its dir needs no second edit. --><script>(function(){", "\n      (function () {\n        var r = document.documentElement;\n        var dirs = langDirs;\n        var code = null;\n        var fromQuery = /[?&]lang=([a-zA-Z-]+)/.exec(location.search);\n        if (fromQuery) code = decodeURIComponent(fromQuery[1]);\n        if (!code) { var ck = /(?:^|; )django_language=([^;]+)/.exec(document.cookie); if (ck) code = decodeURIComponent(ck[1]); }\n        if (!code) { try { code = sessionStorage.getItem('fusion-lang') || localStorage.getItem('fusion-lang'); } catch (e) {} }\n        if (!code && navigator.language) code = navigator.language.split('-')[0];\n        if (code && dirs[code]) {\n          r.lang = code;\n          r.dir = dirs[code];\n          if (fromQuery) { try { sessionStorage.setItem('fusion-lang', code); localStorage.setItem('fusion-lang', code); } catch (e) {} }\n        } else if (code) {\n          r.dir = 'ltr';\n        }\n      })();\n    })();<\/script><!-- Progressive enhancement guard: without JavaScript the Alpine reveal\n         classes never fire, so force all scroll-reveal content visible. -->", "<noscript><style>\n        .reveal, .hero__eyebrow, .hero__heading, .hero__intro, .hero__actions, .hero__source-toggle {\n          opacity: 1 !important;\n          transform: none !important;\n          transition: none !important;\n        }\n        /* Brand boards: keep the construction mark full-size (its spring-scale\n           resting state is 0.9 and only reveal-visible would lift it). */\n        .brand-board__construction .product-logo {\n          transform: none !important;\n          transition: none !important;\n        }\n      </style></noscript>", '</head> <body class="is-hydrating"> <!-- HTMX global in-flight indicator \u2014 shows a branded skeleton overlay\n         while hx- requests are pending.  Toggled by htmx-bootstrap.ts via\n         the `.htmx-request` class.  Respects reduced-motion preference. --> <div id="htmx-global-indicator" class="htmx-indicator-overlay" aria-hidden="true" role="status" aria-live="polite"> <!-- Progress bar (top edge) --> <div class="htmx-indicator-progress" aria-hidden="true"> <div class="htmx-indicator-progress__bar"></div> </div> <!-- Request target label \u2014 shows which region is being swapped --> <p class="htmx-indicator__target" id="htmx-indicator-target" aria-hidden="true"></p> <!-- Branded skeleton: hero \u2192 stats \u2192 cards mirrors a full page layout --> <div class="htmx-indicator-skeleton"> <!-- Hero skeleton --> <div class="htmx-indicator-skeleton__hero"> <span class="fusion-skeleton__line fusion-skeleton__line--tag" style="width:10rem;margin-inline:auto"></span> <span class="fusion-skeleton__line fusion-skeleton__line--hero"></span> <span class="fusion-skeleton__line" style="width:55%"></span> <div class="htmx-indicator-skeleton__ctas"> <span class="fusion-skeleton__line fusion-skeleton__line--btn" style="width:9rem"></span> <span class="fusion-skeleton__line fusion-skeleton__line--btn" style="width:8rem;opacity:0.6"></span> </div> </div> <!-- Stats row skeleton --> <div class="htmx-indicator-skeleton__stats"> ', ' </div> <!-- Card grid skeleton --> <div class="htmx-indicator-skeleton__cards"> ', ' </div> </div> <!-- Footer hint \u2014 switches between "Loading\u2026" and elapsed time --> <p class="htmx-indicator__hint" id="htmx-indicator-hint"> <span class="htmx-indicator__pulse" aria-hidden="true"></span>\nLoading&hellip;\n</p> </div> <div class="flex min-h-dvh flex-col"> ', '  <a href="#page-region" class="sr-only focus-visible:not-sr-only focus-visible:fixed focus-visible:left-4 focus-visible:top-4 focus-visible:z-[60] focus-visible:rounded-md focus-visible:border focus-visible:border-op-ink focus-visible:bg-op-paper focus-visible:px-4 focus-visible:py-2 focus-visible:text-sm focus-visible:font-medium focus-visible:text-op-ink focus-visible:shadow-lg">\nSkip to main content\n</a> ', ' <!-- overflow-x-hidden: GSAP pinning/scrubbing/scale animations must\n           never leak horizontal scrollbars on any road.\n           id="page-region" \u2014 the stable HTMX navigation swap target, shared\n           with the Django shell (backend pages/base.html). Header/footer\n           links render hx-get/hx-target/hx-swap/hx-push-url from the backend\n           fragment contract (/apis/fragments/), so a click swaps this region\n           instead of reloading the document. --> <main id="page-region" data-fusion-target="page-region" class="flex-1 w-full max-w-full overflow-x-hidden"> ', " </main> ", " </div> ", " ", " ", " <!-- SSR data bridge \u2192 Redux initial state (site + page + config).\n         Injected via set:html so Astro emits the pre-serialized JSON verbatim\n         (template expressions are never evaluated inside <script> tags). --> ", " <!-- Skeleton \u2192 hydration pipeline: renders backend-driven skeletons,\n         lazy-loads per-component JS/CSS, and swaps on htmx:afterSettle.\n         Degrades gracefully when the Django road's globals are absent. --> ", " <!-- Typed Redux runtime \u2014 the single client store for SSR site/page data. --> ", " <!-- Fusion modular bundle \u2014 scroll reveal, smooth anchors, fragment\n         hydration + typed module re-exports (see src/fusion/). --> ", " <!-- HTMX runtime \u2014 global. Navigation swaps content into #page-region on\n         every page (attributes rendered from the backend fragment contract),\n         so HTMX can no longer be a per-page opt-in. HtmxBootstrap.astro stays\n         for pages that mount fragments directly; the module is idempotent. --> ", " <!-- Site name + fragment contract marker for the client runtime (title\n         sync + debugging). Values are runtime constants, never secrets. --> <script>(function(){", "\n      window.__FUSION_SITE_NAME = siteName;\n      window.__FUSION_FRAGMENT_TARGET = '#page-region';\n    })();<\/script>  </body></html>"], [`<!-- Server-rendered default matches the authored copy (English/LTR); the
     pre-paint language script below re-resolves lang/dir before first paint
     from ?lang= > django_language cookie > storage > browser, exactly like
     the Django road's request-scoped resolution. --><html lang="en" dir="ltr"> <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="generator"`, ">", "<title>", '</title><meta name="title"', '><meta name="description"', '><link rel="canonical"', '><meta property="og:type" content="website"><meta property="og:url"', '><meta property="og:title"', '><meta property="og:description"', '><meta property="og:image"', '><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title"', '><meta name="twitter:description"', '><meta name="twitter:image"', ">", '<meta name="theme-color" content="#FCFCFA"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Public+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">', "", "", "", "<script>(function(){", `
      (function () {
        var root = document.documentElement;
        // Reveal motion is progressive enhancement: CSS keeps all content
        // visible unless JavaScript explicitly opts the document into motion.
        root.classList.add('js');
        // Reveal motion is enabled only after Alpine confirms that its
        // directives are available. Until then the server-rendered document
        // remains fully readable, including when enhancement fails to load.
        document.addEventListener('alpine:init', function () {
          root.classList.add('fusion-motion-ready');
        }, { once: true });
        var stored = null;
        try { stored = localStorage.getItem(THEME_STORAGE_KEY); } catch (e) {}
        var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        var dark = stored ? stored === 'dark' : prefersDark;
        root.classList.remove('light', 'dark');
        root.classList.add(dark ? 'dark' : 'light');
        var meta = document.querySelector('meta[name="theme-color"]');
        if (meta) meta.setAttribute('content', dark ? '#131312' : '#fcfcfa');
      })();
    })();<\/script><link rel="icon" type="image/svg+xml" href="/favicon.svg">`, "<!-- FOUC-free language + direction, resolved before first paint so an RTL\n         language never flashes LTR. This is the inlined twin of\n         \\`\\`resolveRequestLang()\\`\\` (src/lib/translations.ts) \u2014 one precedence\n         order for the whole road:\n\n           ?lang=  >  django_language cookie  >  sessionStorage/localStorage\n                                    >  navigator.language  >  English\n\n         The query param is what makes a language *shareable* (C7): the Astro\n         road ships as a static build, so it cannot vary a path per language,\n         but it can answer a request-scoped language the same way the Django\n         road does. The direction map derives from LANG_META (one catalog), so\n         adding a language or flipping its dir needs no second edit. --><script>(function(){", "\n      (function () {\n        var r = document.documentElement;\n        var dirs = langDirs;\n        var code = null;\n        var fromQuery = /[?&]lang=([a-zA-Z-]+)/.exec(location.search);\n        if (fromQuery) code = decodeURIComponent(fromQuery[1]);\n        if (!code) { var ck = /(?:^|; )django_language=([^;]+)/.exec(document.cookie); if (ck) code = decodeURIComponent(ck[1]); }\n        if (!code) { try { code = sessionStorage.getItem('fusion-lang') || localStorage.getItem('fusion-lang'); } catch (e) {} }\n        if (!code && navigator.language) code = navigator.language.split('-')[0];\n        if (code && dirs[code]) {\n          r.lang = code;\n          r.dir = dirs[code];\n          if (fromQuery) { try { sessionStorage.setItem('fusion-lang', code); localStorage.setItem('fusion-lang', code); } catch (e) {} }\n        } else if (code) {\n          r.dir = 'ltr';\n        }\n      })();\n    })();<\/script><!-- Progressive enhancement guard: without JavaScript the Alpine reveal\n         classes never fire, so force all scroll-reveal content visible. -->", "<noscript><style>\n        .reveal, .hero__eyebrow, .hero__heading, .hero__intro, .hero__actions, .hero__source-toggle {\n          opacity: 1 !important;\n          transform: none !important;\n          transition: none !important;\n        }\n        /* Brand boards: keep the construction mark full-size (its spring-scale\n           resting state is 0.9 and only reveal-visible would lift it). */\n        .brand-board__construction .product-logo {\n          transform: none !important;\n          transition: none !important;\n        }\n      </style></noscript>", '</head> <body class="is-hydrating"> <!-- HTMX global in-flight indicator \u2014 shows a branded skeleton overlay\n         while hx- requests are pending.  Toggled by htmx-bootstrap.ts via\n         the \\`.htmx-request\\` class.  Respects reduced-motion preference. --> <div id="htmx-global-indicator" class="htmx-indicator-overlay" aria-hidden="true" role="status" aria-live="polite"> <!-- Progress bar (top edge) --> <div class="htmx-indicator-progress" aria-hidden="true"> <div class="htmx-indicator-progress__bar"></div> </div> <!-- Request target label \u2014 shows which region is being swapped --> <p class="htmx-indicator__target" id="htmx-indicator-target" aria-hidden="true"></p> <!-- Branded skeleton: hero \u2192 stats \u2192 cards mirrors a full page layout --> <div class="htmx-indicator-skeleton"> <!-- Hero skeleton --> <div class="htmx-indicator-skeleton__hero"> <span class="fusion-skeleton__line fusion-skeleton__line--tag" style="width:10rem;margin-inline:auto"></span> <span class="fusion-skeleton__line fusion-skeleton__line--hero"></span> <span class="fusion-skeleton__line" style="width:55%"></span> <div class="htmx-indicator-skeleton__ctas"> <span class="fusion-skeleton__line fusion-skeleton__line--btn" style="width:9rem"></span> <span class="fusion-skeleton__line fusion-skeleton__line--btn" style="width:8rem;opacity:0.6"></span> </div> </div> <!-- Stats row skeleton --> <div class="htmx-indicator-skeleton__stats"> ', ' </div> <!-- Card grid skeleton --> <div class="htmx-indicator-skeleton__cards"> ', ' </div> </div> <!-- Footer hint \u2014 switches between "Loading\u2026" and elapsed time --> <p class="htmx-indicator__hint" id="htmx-indicator-hint"> <span class="htmx-indicator__pulse" aria-hidden="true"></span>\nLoading&hellip;\n</p> </div> <div class="flex min-h-dvh flex-col"> ', '  <a href="#page-region" class="sr-only focus-visible:not-sr-only focus-visible:fixed focus-visible:left-4 focus-visible:top-4 focus-visible:z-[60] focus-visible:rounded-md focus-visible:border focus-visible:border-op-ink focus-visible:bg-op-paper focus-visible:px-4 focus-visible:py-2 focus-visible:text-sm focus-visible:font-medium focus-visible:text-op-ink focus-visible:shadow-lg">\nSkip to main content\n</a> ', ' <!-- overflow-x-hidden: GSAP pinning/scrubbing/scale animations must\n           never leak horizontal scrollbars on any road.\n           id="page-region" \u2014 the stable HTMX navigation swap target, shared\n           with the Django shell (backend pages/base.html). Header/footer\n           links render hx-get/hx-target/hx-swap/hx-push-url from the backend\n           fragment contract (/apis/fragments/), so a click swaps this region\n           instead of reloading the document. --> <main id="page-region" data-fusion-target="page-region" class="flex-1 w-full max-w-full overflow-x-hidden"> ', " </main> ", " </div> ", " ", " ", " <!-- SSR data bridge \u2192 Redux initial state (site + page + config).\n         Injected via set:html so Astro emits the pre-serialized JSON verbatim\n         (template expressions are never evaluated inside <script> tags). --> ", " <!-- Skeleton \u2192 hydration pipeline: renders backend-driven skeletons,\n         lazy-loads per-component JS/CSS, and swaps on htmx:afterSettle.\n         Degrades gracefully when the Django road's globals are absent. --> ", " <!-- Typed Redux runtime \u2014 the single client store for SSR site/page data. --> ", " <!-- Fusion modular bundle \u2014 scroll reveal, smooth anchors, fragment\n         hydration + typed module re-exports (see src/fusion/). --> ", " <!-- HTMX runtime \u2014 global. Navigation swaps content into #page-region on\n         every page (attributes rendered from the backend fragment contract),\n         so HTMX can no longer be a per-page opt-in. HtmxBootstrap.astro stays\n         for pages that mount fragments directly; the module is idempotent. --> ", " <!-- Site name + fragment contract marker for the client runtime (title\n         sync + debugging). Values are runtime constants, never secrets. --> <script>(function(){", "\n      window.__FUSION_SITE_NAME = siteName;\n      window.__FUSION_FRAGMENT_TARGET = '#page-region';\n    })();<\/script>  </body></html>"])), addAttribute(Astro2.generator, "content"), noindex && renderTemplate`<meta name="robots" content="noindex, nofollow">`, pageTitle, addAttribute(pageTitle, "content"), addAttribute(description, "content"), addAttribute(canonical, "href"), addAttribute(canonical, "content"), addAttribute(pageTitle, "content"), addAttribute(description, "content"), addAttribute(absoluteUrl(ogImage$1), "content"), addAttribute(pageTitle, "content"), addAttribute(description, "content"), addAttribute(absoluteUrl(ogImage$1), "content"), siteSettings?.twitter_handle && renderTemplate`<meta name="twitter:site"${addAttribute(`@${siteSettings.twitter_handle.replace(/^@/, "")}`, "content")}>`, analyticsIds.gtm && renderTemplate(_a || (_a = __template(["<script", " async><\/script>"])), addAttribute(`https://www.googletagmanager.com/gtm.js?id=${encodeURIComponent(analyticsIds.gtm)}`, "src")), analyticsIds.gtm && renderTemplate(_b || (_b = __template(["<script>(function(){", "\n        window.dataLayer = window.dataLayer || [];\n        function gtag() { window.dataLayer.push(arguments); }\n        gtag('js', new Date());\n        gtag('config', analyticId);\n      })();<\/script>"])), defineScriptVars({ analyticId: analyticsIds.gtm })), !analyticsIds.gtm && analyticsIds.ga4 && renderTemplate(_c || (_c = __template(["<script", " async><\/script>"])), addAttribute(`https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(analyticsIds.ga4)}`, "src")), !analyticsIds.gtm && analyticsIds.ga4 && renderTemplate(_d || (_d = __template(["<script>(function(){", "\n        window.dataLayer = window.dataLayer || [];\n        function gtag() { window.dataLayer.push(arguments); }\n        gtag('js', new Date());\n        gtag('config', analyticId);\n      })();<\/script>"])), defineScriptVars({ analyticId: analyticsIds.ga4 })), defineScriptVars({ THEME_STORAGE_KEY }), renderComponent($$result, "AssetPreload", $$AssetPreload, { "manifest": assetManifest }), defineScriptVars({ langDirs }), maybeRenderHead(), renderHead(), [1, 2, 3, 4].map(() => renderTemplate`<span class="htmx-indicator-skeleton__stat"> <span class="fusion-skeleton__line fusion-skeleton__line--stat-value" style="width:4rem"></span> <span class="fusion-skeleton__line" style="width:70%"></span> </span>`), [1, 2, 3].map(() => renderTemplate`<span class="fusion-skeleton__card"></span>`), banner && renderTemplate`<aside${addAttribute(`site-banner site-banner--${banner.style}`, "class")} role="status" aria-live="polite"> ${renderComponent($$result, "Fragment", Fragment, {}, { "default": async ($$result2) => renderTemplate`${unescapeHTML(banner.text)}` })} </aside>`, renderComponent($$result, "Header", $$Header, { "siteName": siteName, "navItems": navItems }), renderSlot($$result, $$slots["default"]), renderComponent($$result, "Footer", $$Footer, { "siteSettings": siteSettings, "siteName": siteName }), renderComponent($$result, "CookieConsent", $$CookieConsent, {}), renderComponent($$result, "LoginModal", $$LoginModal, {}), renderComponent($$result, "BrandModal", $$BrandModal, {}), renderComponent($$result, "Fragment", Fragment, {}, { "default": async ($$result2) => renderTemplate`${unescapeHTML(`<script type="application/json" id="fusion-site-data">${bridgeJson}<\/script>`)}` }), renderComponent($$result, "SkeletonBridge", $$SkeletonBridge, {}), renderScript($$result, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/layouts/Layout.astro?astro&type=script&index=0&lang.ts"), renderScript($$result, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/layouts/Layout.astro?astro&type=script&index=1&lang.ts"), renderScript($$result, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/layouts/Layout.astro?astro&type=script&index=2&lang.ts"), defineScriptVars({ siteName }));
}, "/Users/mammhoud/Workspace/projects/Clients/custom-platform/frontend/src/layouts/Layout.astro", void 0);

export { $$Layout as $, cachedNavigation as a, cachedPageData as b, cachedSiteSettings as c, fetchPageList as d, browserEndpoint as e, fusionApiUrl as f, cachedContact as g, cachedFragment as h, fetchCourseDetail as i, fetchCourseList as j, sectionHead as s };
