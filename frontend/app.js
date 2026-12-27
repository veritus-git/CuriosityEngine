/**
 * CuriosityEngine - Zen Knowledge Interface Application
 * Fully associative, vector-backed knowledge interface with SaaS Landing Page,
 * Dynamic Starter Sparks, Slide Wizard Onboarding, and Focus Hub.
 * Adheres strictly to i18n - zero hardcoded UI strings.
 */

(function () {
    'use strict';

    // ─── Default Bundled Polish Dictionary (Zero-Latency Fallback) ───
    const DEFAULT_LANG_PL = {
        "meta": { "code": "pl", "name": "Polish", "native_name": "Polski" },
        "nav": {
            "brand": "CuriosityEngine",
            "compass": "Kompas",
            "constellation": "Konstelacja",
            "sparks": "Schowek ({n})",
            "history": "Historia",
            "settings": "Ustawienia",
            "logout": "Wyloguj",
            "login_btn": "Zaloguj się",
            "register_btn": "Zarejestruj się",
            "user_dashboard": "Panel wiedzy",
            "user_settings": "Ustawienia",
            "user_logout": "Wyloguj się"
        },
        "landing": {
            "badge": "Nowy Wymiar Ciekawości & Nauki",
            "title_static": "Ucz się przez",
            "dynamic_phrases": [
                "modele mentalne.",
                "proste analogie.",
                "pierwsze zasady.",
                "zrozumienie od zera.",
                "połączenia idei."
            ],
            "subtitle": "CuriosityEngine zdejmuje z Ciebie ciężar wyboru i pisania promptów. Łączy pojęcia w asocjacyjną sieć wiedzy, dostarczając zwięzłe modele mentalne i precyzyjne prompty do natychmiastowej eksploracji.",
            "cta_start": "Rozpocznij Eksplorację ➔",
            "cta_login": "Zaloguj się",
            "cta_how": "Zobacz jak to działa ↓",
            "features_badge": "Architektura Poznawcza",
            "features_title": "Cztery Wektory Twojego Umysłu",
            "features_subtitle": "Tradycyjne kursy i liniowe checklisty zawodzą. CuriosityEngine prowadzi Cię przez naturalne zazębianie się wiedzy:",
            "f1_title": "Most Asocjacyjny",
            "f1_tag": "Zazębianie Pojęć",
            "f1_desc": "Odkrywaj idee krzyżujące się z tym, co już wiesz. Koniec ze sztucznym podziałem na sztywne rozdziały.",
            "f2_title": "Nurkowanie Top-Down",
            "f2_tag": "Pierwsze Zasady",
            "f2_desc": "Schodź od ogólnego zjawiska do elementarnych mechanizmów działających pod maską świata technologii i nauki.",
            "f3_title": "Tryb Mental Fog",
            "f3_tag": "Czysta Intuicja",
            "f3_desc": "Gdy jesteś zmęczony i przytłoczony: proste, genialne analogie fizyczne dające natychmiastowe poczucie zrozumienia.",
            "f4_title": "Schowek Myśli",
            "f4_tag": "Schowek na Iskry",
            "f4_desc": "Zapisuj przelotne myśli i skojarzenia, by ich nie zapomnieć. Silnik połączy je w grafie i przypomni o nich we właściwym momencie."
        },
        "greeting": {
            "late_night": "Nocne przemyślenia.",
            "morning": "Dzień dobry.",
            "afternoon": "Dzień dobry.",
            "evening": "Dobry wieczór.",
            "night_owl": "Tryb nocnej sowy."
        },
        "auth": {
            "title": "CuriosityEngine",
            "subtitle": "Osobisty silnik asocjacyjny i mapa ciekawości.",
            "username": "Nazwa użytkownika",
            "password": "Hasło",
            "submit": "Wejdź do systemu",
            "close_modal": "Zamknij",
            "login_title": "Zaloguj się",
            "login_subtitle": "Wróć do swojej osobistej konstelacji wiedzy.",
            "login_submit": "Zaloguj się",
            "switch_to_register": "Nie masz jeszcze konta? Zarejestruj się",
            "register_title": "Utwórz konto",
            "register_subtitle": "Rozpocznij swoją asocjacyjną podróż z CuriosityEngine.",
            "register_submit": "Zarejestruj się",
            "switch_to_login": "Masz już konto? Zaloguj się",
            "first_setup_title": "Witaj w CuriosityEngine!",
            "first_setup_subtitle": "Baza danych jest pusta. Utwórz pierwsze konto, aby rozpocząć korzystanie.",
            "first_setup_submit": "Utwórz konto i rozpocznij"
        },
        "onboarding": {
            "badge": "Personalizacja",
            "step1_title": "Co Cię najbardziej pociąga?",
            "step1_subtitle": "Wybierz dziedziny lub dodaj własne pasje. Silnik użyje ich do asocjacji:",
            "custom_chip_placeholder": "Wpisz własną pasję (np. teoria gier, kryptografia)...",
            "add_chip_btn": "+ Dodaj",
            "domains": {
                "math": "📐 Matematyka",
                "cs": "💻 Informatyka & Programowanie",
                "physics": "🌌 Fizyka & Kosmologia",
                "biology": "🧬 Biologia & Neuronauka",
                "hardware": "⚡ Elektronika & Sprzęt",
                "gamedev": "🎮 Tworzenie Gier & Grafika 3D",
                "ai": "🧠 Sztuczna Inteligencja",
                "philosophy": "🏛️ Filozofia & Teoria Poznania",
                "economics": "📈 Ekonomia & Teoria Gier",
                "linguistics": "🗣️ Językoznawstwo & Komunikacja"
            },
            "step1_required_error": "Wybierz przynajmniej jedną dziedzinę",
            "step2_title": "Twój punkt wyjścia",
            "step2_subtitle": "Wybierz preferowany styl modeli mentalnych i głębię tłumaczeń:",
            "level_ground_zero_title": "Od Zera / Intuicja",
            "level_ground_zero_tag": "KROK PO KROKU",
            "level_ground_zero_desc": "Zero zbędnego żargonu. Obrazowe analogie z życia codziennego i proste, namacalne modele mentalne.",
            "level_builder_title": "Builder / Systemy",
            "level_builder_tag": "ŁĄCZENIE KROPEK",
            "level_builder_desc": "Znam podstawy techniczne. Chcę rozumieć dlaczego rzeczy działają i łączyć odległe idee w całość.",
            "level_deep_title": "Pod Maską / Ekspert",
            "level_deep_tag": "PIERWSZE ZASADY",
            "level_deep_desc": "Ścisłość techniczna, dekonstrukcja mechanizmów do elementarnych części i analiza nietrywialnych zależności.",
            "step3_title": "O czym ostatnio myślałeś?",
            "step3_subtitle": "Wpisz dowolne pytanie lub myśl z ostatnich dni (lub zostaw puste):",
            "recent_placeholder": "np. jak działają GPU, dlaczego kompresja wideo gubi jakość, jak silnik szachowy ocenia pozycję...",
            "step3_hint": "💡 Możesz zostawić to pole puste - silnik zaproponuje tematy na podstawie Twoich zainteresowań z kroku 1.",
            "btn_next": "Dalej ➔",
            "btn_prev": "← Wstecz",
            "btn_submit": "Wygeneruj moje tematy startowe ✨"
        },
        "cold_start": {
            "badge": "Zimny Start",
            "title": "Wybierz Swój Pierwszy Temat",
            "subtitle": "Oto 4 tematy wygenerowane specjalnie pod Twoje zainteresowania. Wybierz jeden, by zacząć:",
            "reroll_btn": "Zaproponuj inne 4 tematy",
            "custom_thought_btn": "Własna myśl? Pomysł? Pytanie?",
            "custom_view_title": "Wpisz swoją myśl lub pytanie:",
            "custom_view_subtitle": "Silnik wygeneruje 4 bezpośrednie odnogi do Twojego pomysłu.",
            "custom_view_back": "← Wróć do propozycji",
            "custom_placeholder": "Wpisz dowolne pytanie lub myśl...",
            "custom_submit": "Zbadaj ➔"
        },
        "loading": {
            "generating": "CuriosityEngine syntezuje propozycję...",
            "connecting": "Łączenie mostów asocjacyjnych...",
            "onboarding": "Generowanie Twoich 4 unikalnych tematów startowych..."
        },
        "compass": {
            "title": "Kompas Eksploracji",
            "subtitle": "Wybierz wektor na dzisiejszą sesję:",
            "adjacent": "Most Asocjacyjny",
            "adjacent_desc": "Pojęcie zazębiające się z Twoją ostatnią wiedzą",
            "deep_dive": "Nurkowanie Top-Down",
            "deep_dive_desc": "Zasady działania pod maską",
            "spark": "Zbadaj ze Schowka",
            "spark_desc": "Sięgnij po zapisaną myśl ze Schowka",
            "cross_domain": "Inna Galaktyka",
            "cross_domain_desc": "Skok w zupełnie nową dziedzinę",
            "mental_fog": "Tryb Mental Fog",
            "mental_fog_desc": "Proste, fascynujące pojęcie (zero presji)",
            "custom_spark": "Własny Impuls",
            "custom_spark_desc": "Wpisz dowolne pytanie lub hasło",
            "input_placeholder": "Co Cię intryguje?",
            "input_submit": "Generuj temat"
        },
        "focus_card": {
            "proposal_badge": "Dzisiejsza Propozycja",
            "focus_badge": "Aktywna Sesja",
            "why_label": "Most Logiczny",
            "model_label": "Wprowadzenie",
            "accept_btn": "Zbadaj ten temat",
            "skip_btn": "Inna propozycja",
            "reroll_batch_btn": "Nowy zestaw 4 tematów",
            "save_to_sparks_btn": "Zapisz do Schowka",
            "saved_to_sparks_toast": "✓ Zapisano do Schowka!",
            "reject_btn": "Pomiń ten temat",
            "prompt_box_label": "Gotowy Prompt do Twojego LLM",
            "prompt_header_label": "AI Prompt",
            "copy_prompt_tooltip": "Kopiuj prompt do schowka",
            "prompt_copied": "✓ Skopiowano prompt do schowka!",
            "finish_btn": "Oznacz jako opanowane",
            "add_spark_btn": "Zapisz Iskrę",
            "abandon_btn": "Porzuć temat",
            "abandon_toast": "Temat został porzucony.",
            "back_to_discovery_btn": "Wróć do wyboru tematu",
            "loading": "Generowanie propozycji..."
        },
        "complete_modal": {
            "title": "Domknięcie Sesji",
            "subtitle": "Pojęcie {topic} zostaje zapisane w Twoim grafie wiedzy.",
            "co_explored_label": "Czy w trakcie zgłębiłeś coś jeszcze pobocznego?",
            "co_explored_placeholder": "np. czytając o macierzach ogarnąłem też wektory i przekształcenia afiniczne...",
            "co_explored_hint": "AI automatycznie wyciągnie te pojęcia i połączy je w grafie mostami asocjacyjnymi.",
            "notes_label": "Krótka notatka dla siebie (opcjonalnie):",
            "notes_placeholder": "Główny wniosek...",
            "save_btn": "Zapisz do Grafu Wiedzy",
            "cancel_btn": "Anuluj"
        },
        "spark_box": {
            "title": "Schowek Myśli (Spark Inbox)",
            "subtitle": "Zapisuj nagłe myśli, które mignęły Ci w trakcie eksploracji - silnik zachowa je na później.",
            "input_placeholder": "Wpisz myśl lub skojarzenie i wciśnij Enter...",
            "add_btn": "Zapisz Iskrę",
            "empty": "Schowek jest pusty. Wciskaj Spację w dowolnym momencie, by zachować nagłą myśl.",
            "explore_btn": "Zbadaj teraz",
            "dismiss_btn": "Usuń",
            "quick_tip": "Skrót klawiszowy: wciśnij Spację na pulpicie, aby szybko otworzyć Schowek."
        },
        "constellation": {
            "title": "Konstelacja Wiedzy",
            "subtitle": "Interaktywny graf Twoich opanowanych pojęć i mostów asocjacyjnych.",
            "nodes_count": "{n} opanowanych pojęć",
            "empty": "Twój ogród wiedzy czeka na pierwsze pojęcie. Rozpocznij od Kompasu!",
            "back_btn": "← Wróć do Kompasu"
        },
        "history": {
            "title": "Archiwum Poznanych Pojęć",
            "back_btn": "← Wróć",
            "empty": "Brak historii. Twoja podróż zaczyna się od pierwszego tematu."
        },
        "settings": {
            "title": "Ustawienia i Profil",
            "back_btn": "← Wróć",
            "ai_heading": "Status AI & Modele",
            "ai_configured": "Połączono & Aktywne ✓",
            "ai_not_configured": "Brak klucza API ✗",
            "ai_provider_label": "Dostawca AI",
            "ai_primary_model_label": "Model syntezy (główny)",
            "ai_fallback_model_label": "Model rezerwowy (fallback)",
            "ai_embedding_model_label": "Model embeddingów",
            "language_heading": "Język Interfejsu",
            "language_hint": "Wybierz język aplikacji.",
            "address_heading": "Forma Zwrotu AI",
            "address_hint": "Określ jak sztuczna inteligencja ma formułować teksty i zwroty.",
            "profile_heading": "Styl Poznawczy & Poziom",
            "profile_level_label": "Głębia tłumaczeń (punkt wyjścia)",
            "account_heading": "Konto & Bezpieczeństwo",
            "account_logged_as": "Zalogowano jako",
            "account_logout_btn": "Wyloguj się",
            "privacy_heading": "Prywatność & Baza Lokalna",
            "privacy_badge": "100% Lokalne & Bezpieczne",
            "privacy_text": "Wszystkie Twoje dane, embeddingi, dygresje oraz historia eksploracji są przechowywane w lokalnej bazie SQLite. Twój klucz API nigdy nie opuszcza Twojego serwera."
        },
        "errors": {
            "server_down": "Błąd połączenia z serwerem. Upewnij się, że backend działa.",
            "copy_failed": "Nie udało się skopiować promptu."
        },
        "dates": {
            "today": "dzisiaj",
            "yesterday": "wczoraj",
            "days_ago": "{n} dni temu",
            "locale": "pl-PL"
        }
    };

    // ─── Unified State ───
    let state = {
        view: 'LANDING',
        username: null,
        concept: null,
        prompt: null,
        sparksCount: 0,
        masteredCount: 0,
        ai: { configured: false },
        profile: {},
        coldStartActive: false,
        coldStartCards: [],
        batchProposals: null,
        activeVector: 'adjacent',
        isLoadingBatch: false,
        dailyParadox: null,
        isLoadingParadox: false,
        historyItems: [],
        historyFilter: 'all',
        focusStack: []
    };

    let _batchInFlightPromise = null;
    let _batchReqSeq = 0;
    let _introAbortController = null;

    function setIntroLoadingUI(isLoading) {
        const body = $('#focus-reading-body');
        if (body) body.classList.toggle('is-intro-loading', Boolean(isLoading));
        document.body.classList.toggle('is-intro-loading', Boolean(isLoading));
    }

    function sanitizeDashes(str) {
        if (typeof str !== 'string') return '';
        return str.replace(/[\u2012-\u2015]/g, '-');
    }

    // ─── Wizard & Auth State ───
    let wizardCurrentStep = 0;
    let selectedGender = 'male';
    let selectedLevel = 'builder';
    let authMode = 'LOGIN'; // 'LOGIN' | 'REGISTER' | 'FIRST_SETUP'

    // ─── i18n Engine ───
    let lang = JSON.parse(JSON.stringify(DEFAULT_LANG_PL));
    let langCode = 'pl';
    let languages = [];

    function t(key, vars) {
        if (!key) return '';
        const parts = key.split('.');
        let val = lang;
        for (const p of parts) {
            if (val && typeof val === 'object') val = val[p];
            else { val = null; break; }
        }
        if (typeof val !== 'string') {
            // Fallback to bundled dictionary
            let fb = DEFAULT_LANG_PL;
            for (const p of parts) {
                if (fb && typeof fb === 'object') fb = fb[p];
                else { fb = null; break; }
            }
            if (typeof fb === 'string') val = fb;
            else return key;
        }
        if (vars) {
            return sanitizeDashes(val.replace(/\{(\w+)\}/g, (_, k) => vars[k] !== undefined ? vars[k] : `{${k}}`));
        }
        return sanitizeDashes(val);
    }

    // ─── Safe Editorial SVG Sanitizer & KaTeX Renderer ───
    const SAFE_SVG_TAGS = new Set([
        'svg', 'g', 'path', 'line', 'polyline', 'polygon', 'rect', 'circle',
        'ellipse', 'text', 'tspan', 'defs', 'marker', 'lineargradient',
        'radialgradient', 'stop', 'title'
    ]);
    const SAFE_SVG_ATTRS = new Set([
        'viewbox', 'width', 'height', 'fill', 'stroke', 'stroke-width',
        'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'opacity',
        'fill-opacity', 'stroke-opacity', 'd', 'x', 'y', 'x1', 'y1', 'x2', 'y2',
        'cx', 'cy', 'r', 'rx', 'ry', 'points', 'transform', 'font-size',
        'font-weight', 'font-family', 'text-anchor', 'dominant-baseline', 'letter-spacing',
        'dx', 'dy', 'id', 'offset', 'stop-color', 'stop-opacity',
        'markerwidth', 'markerheight', 'refx', 'refy', 'orient', 'marker-end',
        'marker-start', 'xmlns', 'preserveaspectratio'
    ]);

    function sanitizeSvgMarkup(rawSvg) {
        try {
            const match = rawSvg.match(/<svg[\s\S]*<\/svg>/i);
            if (!match) return '';
            const parser = new DOMParser();
            const doc = parser.parseFromString(match[0], 'image/svg+xml');
            if (doc.querySelector('parsererror')) return '';
            const root = doc.documentElement;
            if (!root || root.tagName.toLowerCase() !== 'svg') return '';

            function cleanNode(node) {
                const children = Array.from(node.children || []);
                for (const child of children) {
                    const tag = child.tagName.toLowerCase();
                    if (!SAFE_SVG_TAGS.has(tag)) {
                        child.remove();
                        continue;
                    }
                    for (const attr of Array.from(child.attributes)) {
                        const name = attr.name.toLowerCase();
                        const val = (attr.value || '').trim();
                        if (name.startsWith('on') || !SAFE_SVG_ATTRS.has(name) || /javascript:|data:|expression\(/i.test(val)) {
                            child.removeAttribute(attr.name);
                        }
                    }
                    cleanNode(child);
                }
            }

            for (const attr of Array.from(root.attributes)) {
                const name = attr.name.toLowerCase();
                if (name.startsWith('on') || !SAFE_SVG_ATTRS.has(name)) {
                    root.removeAttribute(attr.name);
                }
            }
            if (!root.getAttribute('viewBox')) {
                root.setAttribute('viewBox', '0 0 380 200');
            }
            root.setAttribute('width', '100%');
            root.setAttribute('preserveAspectRatio', 'xMidYMid meet');
            root.removeAttribute('height');
            root.setAttribute('role', 'img');
            cleanNode(root);
            return `<figure class="editorial-svg-card">${new XMLSerializer().serializeToString(root)}</figure>`;
        } catch (_) {
            return '';
        }
    }

    function renderMathFormula(tex, displayMode = false) {
        const cleanTex = sanitizeDashes((tex || '').trim());
        if (!cleanTex) return '';
        try {
            if (window.katex && typeof window.katex.renderToString === 'function') {
                const rendered = window.katex.renderToString(cleanTex, {
                    displayMode,
                    throwOnError: false,
                    strict: false,
                });
                return displayMode ? `<div class="math-display-block">${rendered}</div>` : rendered;
            }
        } catch (_) {}
        const safe = cleanTex.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        return displayMode
            ? `<div class="math-display-block"><code class="math-fallback">${safe}</code></div>`
            : `<code class="math-fallback">${safe}</code>`;
    }

    // ─── Lightweight Safe Markdown Renderer (Supports [[Links]], KaTeX Math & Sanitized SVG Artifacts) ───
    function renderMarkdown(md) {
        if (!md || typeof md !== 'string') return '';

        let raw = sanitizeDashes(md).trim();
        const blockTokens = [];

        function putBlock(html) {
            const idx = blockTokens.length;
            blockTokens.push(html);
            return `\n\n@@BLOCK_${idx}@@\n\n`;
        }

        // 1. Extract completed fenced ```svg and ```code blocks BEFORE HTML escaping
        raw = raw.replace(/```svg\s*\r?\n([\s\S]*?)```/gi, (_, svgBody) => {
            const html = sanitizeSvgMarkup(svgBody);
            return html ? putBlock(html) : '';
        });

        // Hide incomplete streaming ```svg block behind a sleek loading pill (zero raw XML flicker!)
        raw = raw.replace(/```svg[\s\S]*$/i, () => {
            return putBlock(`<div class="editorial-svg-loading"><span class="rh-dots" aria-hidden="true"><span></span><span></span><span></span></span><span>${escapeHtml(t('feed.drawing_diagram'))}</span></div>`);
        });

        raw = raw.replace(/```[a-zA-Z0-9_-]*\s*\r?\n([\s\S]*?)```/g, (_, codeBody) => {
            const safeCode = codeBody.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').trimEnd();
            return putBlock(`<pre class="article-code-block"><code>${safeCode}</code></pre>`);
        });

        // 2. Extract display math blocks $$...$$ and \[...\]
        raw = raw.replace(/\$\$([\s\S]+?)\$\$/g, (_, tex) => {
            return putBlock(renderMathFormula(tex, true));
        });
        raw = raw.replace(/\\\[([\s\S]+?)\\\]/g, (_, tex) => {
            return putBlock(renderMathFormula(tex, true));
        });

        // Escape raw HTML entities for remaining prose
        let text = raw
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        const lines = text.split(/\r?\n/);
        const out = [];
        let inList = false;
        let inOrderedList = false;
        let listItems = [];
        let pBuffer = [];

        function flushP() {
            if (pBuffer.length > 0) {
                out.push(`<p class="article-p">${pBuffer.map(l => inlineMarkdown(l)).join('<br>')}</p>`);
                pBuffer = [];
            }
        }

        function flushList() {
            if (listItems.length > 0) {
                if (inOrderedList) {
                    out.push(`<ol class="article-list">${listItems.map(li => `<li>${inlineMarkdown(li)}</li>`).join('')}</ol>`);
                } else {
                    out.push(`<ul class="article-list">${listItems.map(li => `<li>${inlineMarkdown(li)}</li>`).join('')}</ul>`);
                }
                listItems = [];
            }
            inList = false;
            inOrderedList = false;
        }

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i];
            const trimmed = line.trim();

            if (!trimmed) {
                flushP();
                flushList();
                continue;
            }

            const tokMatch = trimmed.match(/^@@BLOCK_(\d+)@@$/);
            if (tokMatch) {
                flushP();
                flushList();
                const html = blockTokens[Number(tokMatch[1])];
                if (html) out.push(html);
                continue;
            }

            // Headings (###, ##, #)
            if (trimmed.startsWith('### ')) {
                flushP();
                flushList();
                out.push(`<h3 class="article-h3">${inlineMarkdown(trimmed.slice(4).trim())}</h3>`);
                continue;
            }
            if (trimmed.startsWith('## ')) {
                flushP();
                flushList();
                out.push(`<h2 class="article-h2">${inlineMarkdown(trimmed.slice(3).trim())}</h2>`);
                continue;
            }
            if (trimmed.startsWith('# ')) {
                flushP();
                flushList();
                out.push(`<h2 class="article-h2">${inlineMarkdown(trimmed.slice(2).trim())}</h2>`);
                continue;
            }

            // Blockquotes (Memorable mental-model takeaway callout)
            if (trimmed.startsWith('&gt; ') || trimmed.startsWith('> ')) {
                flushP();
                flushList();
                const content = trimmed.replace(/^(&gt;|>)\s*/, '');
                out.push(`<blockquote class="article-quote">${inlineMarkdown(content)}</blockquote>`);
                continue;
            }

            // Unordered list items (- or *)
            const uListMatch = trimmed.match(/^[-*]\s+(.*)$/);
            if (uListMatch) {
                flushP();
                if (inOrderedList) flushList();
                inList = true;
                listItems.push(uListMatch[1]);
                continue;
            }

            // Ordered list items (1. 2. etc)
            const oListMatch = trimmed.match(/^\d+\.\s+(.*)$/);
            if (oListMatch) {
                flushP();
                if (inList && !inOrderedList) flushList();
                inList = true;
                inOrderedList = true;
                listItems.push(oListMatch[1]);
                continue;
            }

            // Regular paragraph line
            flushList();
            pBuffer.push(trimmed);
        }

        flushP();
        flushList();

        return out.join('');
    }

    function inlineMarkdown(str) {
        const inlineTokens = [];
        function putInline(html) {
            const idx = inlineTokens.length;
            inlineTokens.push(html);
            return `@@INL_${idx}@@`;
        }

        let s = str;
        // 1. Protect inline code `...`
        s = s.replace(/`([^`]+)`/g, (_, code) => putInline(`<code>${code}</code>`));

        // 2. Protect inline LaTeX math \(...\) and $...$ (renders single numbers like $0$, $1$, while guarding currency spans like "$10 albo $20")
        s = s.replace(/\\\(([^\n]+?)\\\)/g, (_, tex) => {
            const unescaped = tex.trim().replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
            return putInline(renderMathFormula(unescaped, false));
        });
        s = s.replace(/\$([^\s$][^$\n]*?[^\s$]|[^\s$])\$/g, (full, tex) => {
            const trimmed = tex.trim();
            if (/^\d+([.,]\d+)?\s+[a-ząćęłńóśźż]{2,}/i.test(trimmed)) return full;
            const unescaped = trimmed.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
            return putInline(renderMathFormula(unescaped, false));
        });

        // 3. Clickable inline concept links [[Canonical Title]] or [[Canonical Title|Display]] (skip self-links)
        const currentTitleLower = (state.concept?.title || '').trim().toLowerCase();
        s = s.replace(/\[\[([^\]|]{2,90})(?:\|([^\]]{1,90}))?\]\]/g, (_, target, display) => {
            const cleanTarget = target.trim();
            const cleanDisplay = (display || target).trim();
            if (currentTitleLower && cleanTarget.toLowerCase() === currentTitleLower) {
                return putInline(`<strong>${cleanDisplay}</strong>`);
            }
            const attrTarget = cleanTarget.replace(/"/g, '&quot;');
            return putInline(
                `<button type="button" class="inline-concept-link" data-concept-target="${attrTarget}">${cleanDisplay}</button>`
            );
        });

        // 4. Bold & italic formatting
        s = s
            .replace(/\*\*\*(.*?)\*\*\*/g, '<strong><em>$1</em></strong>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*([^*]+)\*/g, '<em>$1</em>')
            .replace(/(^|[\s(])_([^_\n]+)_(?=[\s).,!?:;]|$)/g, '$1<em>$2</em>');

        // 5. Restore protected inline tokens
        return s.replace(/@@INL_(\d+)@@/g, (_, idx) => inlineTokens[Number(idx)] || '');
    }

    function applyTranslations() {
        document.querySelectorAll('[data-i18n]').forEach(el => {
            el.textContent = t(el.dataset.i18n);
        });
        document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
            el.placeholder = t(el.dataset.i18nPlaceholder);
        });
        document.querySelectorAll('[data-i18n-html]').forEach(el => {
            el.innerHTML = t(el.dataset.i18nHtml);
        });
        document.documentElement.lang = langCode;
        updateWizardProgress();
        updateAuthModalUI();
        restartHeroTypewriter();
    }

    async function loadLanguage(code) {
        try {
            const cacheBust = `?v=${Date.now()}`;
            let res = await fetch(`/i18n/${code}/ui.json${cacheBust}`).catch(() => null);
            if (!res || !res.ok) {
                res = await fetch(`i18n/${code}/ui.json${cacheBust}`).catch(() => null);
            }
            if (res && res.ok) {
                lang = await res.json();
                langCode = code;
            }
        } catch (err) {
            console.warn(`Failed to load language ${code}, using fallback`, err);
        }
        applyTranslations();
    }

    async function loadLanguageList() {
        try {
            const data = await api('GET', '/api/languages');
            languages = data.languages || [];
        } catch (err) {
            languages = [{ code: 'pl', name: 'Polish', native_name: 'Polski' }, { code: 'en', name: 'English', native_name: 'English' }];
        }

        const sel = $('#topbar-lang-select');
        const settingsSel = $('#select-settings-language');

        if (sel) {
            sel.innerHTML = '';
            languages.forEach(l => {
                const opt = document.createElement('option');
                opt.value = l.code;
                opt.textContent = l.code.toUpperCase();
                sel.appendChild(opt);
            });
            sel.value = langCode;
        }
        if (settingsSel) {
            settingsSel.innerHTML = '';
            languages.forEach(l => {
                const opt = document.createElement('option');
                opt.value = l.code;
                opt.textContent = `${l.name} (${l.code.toUpperCase()})`;
                settingsSel.appendChild(opt);
            });
            settingsSel.value = langCode;
        }

        if (sel) {
            sel.addEventListener('change', async (e) => {
                await switchLanguage(e.target.value);
            });
        }
        if (settingsSel) {
            settingsSel.addEventListener('change', async (e) => {
                await switchLanguage(e.target.value);
            });
        }
    }

    async function switchLanguage(code) {
        await loadLanguage(code);
        localStorage.setItem('curiosity_lang', code);
        if (localStorage.getItem('curiosity_token')) {
            await api('POST', '/api/profile', { language: code }).catch(() => {});
        }
        updateGreetingAndDates();
        populateSettingsView();
        if (state.coldStartActive && state.profile && state.profile.onboarded) {
            await loadColdStartCards();
        }
    }

    function populateSettingsView() {
        const info = $('#settings-ai-info');
        const selectLang = $('#select-settings-language');
        const selectAddress = $('#select-settings-address');
        const selectLevel = $('#select-settings-level');

        if (info) {
            if (state.ai && state.ai.configured) {
                const providerName = state.ai.provider === 'gemini' ? 'Google Gemini' : (state.ai.provider || 'OpenAI-Compatible');
                const embLabel = `${state.ai.embedding_model || 'bge-m3'} (${state.ai.embedding_provider || 'ollama'})`;
                info.innerHTML = `
                    <div>Status: <span class="status-ok">● ${t('settings.ai_configured')} (${escapeHtml(providerName)})</span></div>
                    <div>Model: <code>${escapeHtml(state.ai.model || 'gemini-4-hydrogen-medium')}</code></div>
                    <div>Fallback: <code>${escapeHtml(state.ai.fallback_model || 'gemini-4-hydrogen-low')}</code></div>
                    <div>Embedding: <code>${escapeHtml(embLabel)}</code></div>
                `;
            } else {
                info.innerHTML = `<div>Status: <span class="status-err">● ${t('settings.ai_not_configured')}</span></div>`;
            }
        }

        if (selectLang) {
            selectLang.value = localStorage.getItem('curiosity_lang') || (state.profile && state.profile.language) || 'pl';
        }

        if (selectAddress && state.profile) {
            selectAddress.value = state.profile.form_of_address || 'neutral';
        }

        if (selectLevel && state.profile) {
            selectLevel.value = state.profile.grounding_level || 'builder';
        }
    }

    // ─── Theme Management (Dark Zen Default) ───
    const root = document.documentElement;
    root.setAttribute('data-theme', 'dark');

    // ─── DOM References ───
    const $ = (sel) => document.querySelector(sel);
    const $$ = (sel) => document.querySelectorAll(sel);

    function getViews() {
        return {
            LANDING: $('#view-landing'),
            ONBOARDING: $('#view-onboarding'),
            COLD_START: $('#view-cold-start'),
            DASHBOARD: $('#view-dashboard'),
            CONSTELLATION: $('#view-constellation'),
            HISTORY: $('#view-history'),
            SETTINGS: $('#view-settings'),
        };
    }

    // ─── Global Loading Indicator ───
    function setGlobalLoading(isLoading, textKey = 'loading.generating') {
        const overlay = $('#loading-overlay');
        const textEl = $('#loading-text');
        if (!overlay) return;
        if (isLoading) {
            if (textEl) textEl.textContent = t(textKey);
            overlay.hidden = false;
        } else {
            overlay.hidden = true;
        }
    }

    // ─── API Helper ───
    async function api(method, url, body = null) {
        const opts = {
            method,
            headers: { 'Content-Type': 'application/json' },
        };
        const token = localStorage.getItem('curiosity_token');
        if (token) {
            opts.headers['Authorization'] = `Bearer ${token}`;
        }
        if (body) opts.body = JSON.stringify(body);

        const res = await fetch(url, opts);
        const data = await res.json();

        if (res.status === 401 || res.status === 403) {
            localStorage.removeItem('curiosity_token');
            localStorage.removeItem('curiosity_username');
            showView('LANDING');
            updateTopbarAuthState();
            throw new Error('Unauthorized');
        }
        if (!res.ok) {
            throw new Error(data.error || `Request failed (${res.status})`);
        }
        return data;
    }

    // ─── Topbar User Profile & Auth State ───
    const viewRoutes = {
        'LANDING': '/',
        'DASHBOARD': '/dashboard',
        'ONBOARDING': '/onboarding',
        'COLD_START': '/dashboard', // will handle conditionally
        'CONSTELLATION': '/constellation',
        'HISTORY': '/history',
        'SETTINGS': '/settings'
    };
    
    function updateTopbarAuthState(username = null) {
        const token = localStorage.getItem('curiosity_token');
        const authLinks = $('#topbar-auth-links');
        const userProfile = $('#topbar-user-profile');
        const avatarInitial = $('#user-avatar-initial');
        const dropdownName = $('#user-dropdown-name');
        const langSelect = $('#topbar-lang-select');

        const resolvedUser = username || localStorage.getItem('curiosity_username') || state.username || 'User';

        if (token) {
            if (authLinks) authLinks.hidden = true;
            if (userProfile) userProfile.hidden = false;
            if (avatarInitial) avatarInitial.textContent = resolvedUser.charAt(0).toUpperCase();
            if (dropdownName) dropdownName.textContent = resolvedUser;
            // ALWAYS hide topbar language select when logged in (even on Landing page)
            if (langSelect) langSelect.hidden = true;
        } else {
            if (authLinks) authLinks.hidden = false;
            if (userProfile) userProfile.hidden = true;
            if (langSelect) langSelect.hidden = (state.view !== 'LANDING');
        }
    }

    // ─── SPA Router Initialization ───
    if (typeof Router !== 'undefined') {
        window.appRouter = new Router({
            '/': () => {
                const token = localStorage.getItem('curiosity_token');
                return token ? 'DASHBOARD' : 'LANDING';
            },
            '/dashboard': 'DASHBOARD',
            '/onboarding': () => {
                if (state.coldStartActive && state.profile && state.profile.onboarded) {
                    return 'COLD_START';
                }
                return 'ONBOARDING';
            },
            '/constellation': 'CONSTELLATION',
            '/history': 'HISTORY',
            '/settings': 'SETTINGS'
        }, (viewName) => {
            showView(viewName);
        });
    }

    // ─── View Routing ───
    function showView(viewName) {
        state.view = viewName;
        
        // Sync URL natively
        let targetPath = viewRoutes[viewName];
        if (viewName === 'COLD_START') targetPath = '/onboarding'; // specific request
        
        if (targetPath && window.location.pathname !== targetPath) {
            window.history.pushState({}, '', targetPath);
        }
        const currentViews = getViews();
        Object.entries(currentViews).forEach(([name, el]) => {
            if (!el) return;
            el.hidden = (name !== viewName);
        });
        
        // Show the app after initial view is set
        document.body.setAttribute('data-app-ready', 'true');

        const navLinks = $('#topbar-nav-links');
        const mobileNav = $('#mobile-bottom-nav');
        const floatingBtn = $('#btn-floating-spark');
        const globalProgress = $('#onboarding-global-progress');
        const langSelect = $('#topbar-lang-select');
        const token = localStorage.getItem('curiosity_token');

        // Close user dropdown if open
        const userMenu = $('#user-dropdown-menu');
        if (userMenu) userMenu.hidden = true;

        // Reset any inline accent hue override
        document.documentElement.style.removeProperty('--hue-primary');

        // Maintain vector theme for all authenticated views
        if (viewName === 'LANDING' || viewName === 'ONBOARDING' || viewName === 'COLD_START') {
            document.body.removeAttribute('data-vector-theme');
        } else {
            // Only update it if we are explicitly rendering the dashboard
            if (viewName === 'DASHBOARD') {
                document.body.setAttribute('data-vector-theme', state.concept?.source_mode || state.activeVector || 'adjacent');
            }
        }
        
        if (viewName !== 'DASHBOARD') {
            document.body.removeAttribute('data-focus-active');
            const stickyHero = document.getElementById('focus-sticky-hero');
            if (stickyHero) stickyHero.hidden = true;
        }

        if (viewName === 'LANDING') {
            if (navLinks) navLinks.hidden = true;
            if (mobileNav) mobileNav.hidden = true;
            if (floatingBtn) floatingBtn.hidden = true;
            if (globalProgress) globalProgress.hidden = true;
            if (langSelect) langSelect.hidden = Boolean(token);
            restartHeroTypewriter();
        } else if (viewName === 'ONBOARDING') {
            if (navLinks) navLinks.hidden = true;
            if (mobileNav) mobileNav.hidden = true;
            if (floatingBtn) floatingBtn.hidden = true;
            if (globalProgress) globalProgress.hidden = false;
            if (langSelect) langSelect.hidden = true;
            setWizardStep(0);
        } else if (viewName === 'COLD_START') {
            if (navLinks) navLinks.hidden = true;
            if (mobileNav) mobileNav.hidden = true;
            if (floatingBtn) floatingBtn.hidden = true;
            if (globalProgress) globalProgress.hidden = true;
            if (langSelect) langSelect.hidden = true;
        } else {
            if (navLinks) navLinks.hidden = false;
            if (mobileNav) mobileNav.hidden = false;
            if (floatingBtn) floatingBtn.hidden = false;
            if (globalProgress) globalProgress.hidden = true;
            if (langSelect) langSelect.hidden = true;
            $$('#mobile-bottom-nav .mobile-nav-item[data-mobile-view]').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.mobileView === viewName);
            });
        }

        updateTopbarAuthState();
    }

    function updateSparksNavBadge(count) {
        const n = Number(count) || 0;
        const desktopLabel = $('#nav-sparks-label');
        if (desktopLabel) {
            desktopLabel.textContent = t('nav.sparks', { n });
        }
        const mobileLabel = $('#mobile-nav-sparks-label');
        if (mobileLabel) {
            const raw = t('nav.sparks', { n });
            mobileLabel.textContent = raw.replace(/\s*\(\d+\)\s*$/, '').trim();
        }
        const mobileBadge = $('#mobile-nav-sparks-badge');
        if (mobileBadge) {
            mobileBadge.textContent = n > 99 ? '99+' : String(n);
            mobileBadge.hidden = n <= 0;
        }
    }

    function showToast(message) {
        const toast = $('#toast');
        const text = $('#toast-text');
        if (!toast || !text) return;
        text.textContent = message;
        toast.hidden = false;
        setTimeout(() => {
            toast.hidden = true;
        }, 3000);
    }

    function updateGreetingAndDates() {
        const dateEl = $('#topbar-date');
        const greetingEl = $('#greeting-title');
        const locale = t('dates.locale') || 'pl-PL';

        if (dateEl) {
            dateEl.textContent = new Date().toLocaleDateString(locale, {
                weekday: 'long',
                month: 'short',
                day: 'numeric',
            });
        }

        if (greetingEl) {
            const h = new Date().getHours();
            let greetingKey = 'greeting.morning';
            if (h < 6) greetingKey = 'greeting.late_night';
            else if (h < 12) greetingKey = 'greeting.morning';
            else if (h < 17) greetingKey = 'greeting.afternoon';
            else if (h < 21) greetingKey = 'greeting.evening';
            else greetingKey = 'greeting.night_owl';
            greetingEl.textContent = t(greetingKey);
        }
    }

    // ─── Landing Page Dynamic Typewriter ───
    let typewriterTimeout = null;
    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;

    function restartHeroTypewriter() {
        if (typewriterTimeout) clearTimeout(typewriterTimeout);
        charIndex = 0;
        isDeleting = false;
        phraseIndex = 0;
        typeHeroText();
    }

    function typeHeroText() {
        const textEl = $('#hero-dynamic-text');
        if (!textEl) return;

        const phrases = (lang.landing && lang.landing.dynamic_phrases) || [
            "modele mentalne.",
            "proste analogie.",
            "pierwsze zasady.",
            "zrozumienie od zera.",
            "połączenia idei."
        ];

        const currentPhrase = phrases[phraseIndex % phrases.length];

        if (isDeleting) {
            charIndex--;
            textEl.textContent = currentPhrase.substring(0, charIndex);
        } else {
            charIndex++;
            textEl.textContent = currentPhrase.substring(0, charIndex);
        }

        let typeSpeed = isDeleting ? 35 : 75;

        if (!isDeleting && charIndex === currentPhrase.length) {
            typeSpeed = 2000;
            isDeleting = true;
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex++;
            typeSpeed = 350;
        }

        typewriterTimeout = setTimeout(typeHeroText, typeSpeed);
    }

    // ─── Auth Modal Controller (3 States) ───
    async function openAuthModal(preferredMode = 'LOGIN') {
        const modalBackdrop = $('#auth-modal-backdrop');
        const err = $('#auth-error');
        if (err) err.style.display = 'none';

        try {
            const status = await api('GET', '/api/auth/status').catch(() => ({ has_users: false, user_count: 0 }));
            if (!status.has_users || status.user_count === 0) {
                authMode = 'FIRST_SETUP';
            } else {
                authMode = preferredMode === 'REGISTER' ? 'REGISTER' : 'LOGIN';
            }
        } catch (e) {
            authMode = preferredMode;
        }

        updateAuthModalUI();
        if (modalBackdrop) modalBackdrop.hidden = false;
        const input = $('#auth-username');
        if (input) setTimeout(() => input.focus(), 60);
    }

    function closeAuthModal() {
        const modalBackdrop = $('#auth-modal-backdrop');
        if (modalBackdrop) modalBackdrop.hidden = true;
        const err = $('#auth-error');
        if (err) err.style.display = 'none';
    }

    function updateAuthModalUI() {
        const titleEl = $('#auth-card-title');
        const subtitleEl = $('#auth-card-subtitle');
        const submitTextEl = $('#auth-submit-text');
        const switchBtn = $('#btn-auth-switch');

        if (!titleEl || !subtitleEl || !submitTextEl || !switchBtn) return;

        if (authMode === 'FIRST_SETUP') {
            titleEl.textContent = t('auth.first_setup_title');
            subtitleEl.textContent = t('auth.first_setup_subtitle');
            submitTextEl.textContent = t('auth.first_setup_submit');
            switchBtn.style.display = 'none';
        } else if (authMode === 'REGISTER') {
            titleEl.textContent = t('auth.register_title');
            subtitleEl.textContent = t('auth.register_subtitle');
            submitTextEl.textContent = t('auth.register_submit');
            switchBtn.textContent = t('auth.switch_to_login');
            switchBtn.style.display = 'inline-block';
        } else {
            // LOGIN
            titleEl.textContent = t('auth.login_title');
            subtitleEl.textContent = t('auth.login_subtitle');
            submitTextEl.textContent = t('auth.login_submit');
            switchBtn.textContent = t('auth.switch_to_register');
            switchBtn.style.display = 'inline-block';
        }
    }

    // ─── Onboarding Slide Wizard Controller (Fluid Motion Engine) ───
    let isWizardTransitioning = false;

    function setWizardStep(targetStep) {
        const prevStep = (wizardCurrentStep !== undefined) ? wizardCurrentStep : targetStep;
        wizardCurrentStep = targetStep;

        const slides = [
            $('#wizard-slide-0'),
            $('#wizard-slide-1'),
            $('#wizard-slide-2'),
            $('#wizard-slide-3')
        ];

        const outgoingSlide = slides[prevStep];
        const incomingSlide = slides[targetStep];

        if (!incomingSlide) {
            updateWizardProgress();
            return;
        }

        const isForward = targetStep >= prevStep;
        const enterAnimClass = isForward ? 'slide-enter-forward' : 'slide-enter-backward';
        const exitAnimClass = isForward ? 'slide-exit-forward' : 'slide-exit-backward';

        if (outgoingSlide && outgoingSlide !== incomingSlide && !outgoingSlide.hidden) {
            isWizardTransitioning = true;

            // Prepare outgoing slide animation
            outgoingSlide.classList.remove('slide-enter-forward', 'slide-enter-backward', 'slide-exit-forward', 'slide-exit-backward');
            outgoingSlide.classList.add(exitAnimClass);

            // Prepare incoming slide animation
            incomingSlide.classList.remove('slide-enter-forward', 'slide-enter-backward', 'slide-exit-forward', 'slide-exit-backward');
            incomingSlide.classList.add(enterAnimClass);
            incomingSlide.hidden = false;

            setTimeout(() => {
                outgoingSlide.hidden = true;
                outgoingSlide.classList.remove(exitAnimClass);
                isWizardTransitioning = false;
            }, 300);
        } else {
            slides.forEach((slide, idx) => {
                if (slide) {
                    slide.hidden = (idx !== targetStep);
                    slide.classList.remove('slide-enter-forward', 'slide-enter-backward', 'slide-exit-forward', 'slide-exit-backward');
                }
            });
            incomingSlide.classList.add(enterAnimClass);
        }

        updateWizardProgress();
    }

    function updateWizardProgress() {
        const progressFill = $('#wizard-progress-fill');
        if (progressFill) {
            progressFill.style.width = `${(wizardCurrentStep / 3) * 100}%`;
        }
    }

    // ─── Cold Start & Dynamic Starter Cards ───
    async function loadColdStartCards() {
        try {
            const data = await api('GET', `/api/cold-start-cards?lang=${langCode}&v=${Date.now()}`);
            state.coldStartCards = data.cards || [];
            renderColdStartCards();
        } catch (err) {
            console.error('Failed to load cold start cards:', err);
        }
    }

    function renderColdStartCards() {
        const container = $('#cold-start-cards-container');
        if (!container) return;
        container.innerHTML = '';

        state.coldStartCards.forEach(card => {
            const cardEl = document.createElement('div');
            cardEl.className = 'spark-card';
            cardEl.innerHTML = `
                <span class="spark-card__tag">${escapeHtml(card.tag || 'General')}</span>
                <h3 class="spark-card__title">${escapeHtml(card.title)}</h3>
                <p class="spark-card__desc">${escapeHtml(card.spark)}</p>
            `;
            cardEl.addEventListener('click', () => {
                triggerStarterSelection(card.title, card.tag, card.spark);
            });
            container.appendChild(cardEl);
        });
    }

    async function triggerStarterSelection(title, domain, summary) {
        try {
            const res = await api('POST', '/api/topics/select-starter-fast', {
                title: title,
                domain: domain || 'General',
                summary: summary || ''
            });

            state.concept = res.concept;
            state.prompt = res.prompt;
            state.messages = res.messages || [];
            state.chips = res.chips || [];
            state.relatedConcepts = res.related_concepts || [];
            state.coldStartActive = false;
            renderDashboard('focus');
            showView('DASHBOARD');
            if (res.needs_intro && state.concept?.id) {
                setIntroLoadingUI(true);
                streamActiveIntro(state.concept.id);
            } else {
                setIntroLoadingUI(false);
            }
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        }
    }

    // ─── Batch 4-Vector Topic Suggestions (Concurrency-Safe, Zero Spurious Overwrites) ───
    async function loadBatchSuggestions(forceReroll = false) {
        if (state.concept && state.concept.status === 'active') {
            renderDashboard('focus');
            showView('DASHBOARD');
            return;
        }
        // Reuse existing loaded batch unless user explicitly requested fresh picks
        const existingCount = state.batchProposals ? Object.values(state.batchProposals).filter(c => c && c.feedback !== -1).length : 0;
        if (!forceReroll && existingCount > 0) {
            renderDashboard('discovery');
            showView('DASHBOARD');
            return;
        }
        // Join already in-flight request instead of firing duplicate overlapping generations
        if (state.isLoadingBatch && _batchInFlightPromise && !forceReroll) {
            return _batchInFlightPromise;
        }

        const seq = ++_batchReqSeq;
        state.isLoadingBatch = true;
        const rerollBtn = $('#btn-dashboard-reroll-batch');
        if (rerollBtn) {
            rerollBtn.classList.add('loading');
            rerollBtn.disabled = true;
        }
        renderDailyFeed();

        const promise = (async () => {
            try {
                const data = await api('POST', '/api/topics/batch-suggest', { force: Boolean(forceReroll) });
                if (seq !== _batchReqSeq || (state.concept && state.concept.status === 'active')) {
                    return;
                }
                state.batchProposals = data.proposals || {};
                state.coldStartActive = false;
            } catch (err) {
                if (seq === _batchReqSeq) {
                    showToast(err.message || t('errors.server_down'));
                }
            } finally {
                if (seq === _batchReqSeq) {
                    state.isLoadingBatch = false;
                    _batchInFlightPromise = null;
                    if (rerollBtn) {
                        rerollBtn.classList.remove('loading');
                        rerollBtn.disabled = false;
                    }
                    if (!(state.concept && state.concept.status === 'active')) {
                        renderDashboard('discovery');
                        showView('DASHBOARD');
                    }
                }
            }
        })();

        _batchInFlightPromise = promise;
        return promise;
    }

    const FEED_VECTOR_ORDER = ['adjacent', 'deep_dive', 'cross_domain', 'mental_fog'];

    function getFeedVectorLabel(vector) {
        const keyMap = {
            adjacent: 'feed.tag_adjacent',
            deep_dive: 'feed.tag_deep_dive',
            cross_domain: 'feed.tag_cross_domain',
            mental_fog: 'feed.tag_mental_fog',
        };
        return t(keyMap[vector] || 'feed.tag_adjacent');
    }

    function renderDailyFeed() {
        const grid = $('#feed-cards-grid');
        if (!grid) return;

        const proposals = state.batchProposals || {};
        const cards = FEED_VECTOR_ORDER
            .map(v => proposals[v])
            .filter(c => c && c.id && c.feedback !== -1);

        // Also include any remaining proposals with other keys
        Object.values(proposals).forEach(c => {
            if (c && c.id && c.feedback !== -1 && !cards.some(x => x.id === c.id)) {
                cards.push(c);
            }
        });

        grid.innerHTML = '';

        if (state.isLoadingBatch && cards.length === 0) {
            const status = document.createElement('div');
            status.className = 'feed-vector-status';
            status.innerHTML = `<div class="rh-thinking-pill"><span>${escapeHtml(t('feed.vector_loading'))}</span><span class="rh-dots" aria-hidden="true"><span></span><span></span><span></span></span></div>`;
            grid.appendChild(status);
            for (let i = 0; i < 4; i++) {
                const sk = document.createElement('div');
                sk.className = 'feed-card feed-card--skeleton';
                sk.innerHTML = `
                    <div class="skel-line skel-line--sm"></div>
                    <div class="skel-line skel-line--lg"></div>
                    <div class="skel-line skel-line--md"></div>
                    <div class="skel-line skel-line--md"></div>
                `;
                grid.appendChild(sk);
            }
            return;
        }

        if (cards.length === 0) {
            const empty = document.createElement('div');
            empty.className = 'feed-empty-card';
            empty.innerHTML = `<p>${escapeHtml(t('focus_card.loading'))}</p>`;
            grid.appendChild(empty);
            return;
        }

        cards.forEach((concept, idx) => {
            const vec = concept.source_mode || FEED_VECTOR_ORDER[idx] || 'adjacent';
            const card = document.createElement('article');
            card.className = 'feed-card';
            card.dataset.vector = vec;
            card.tabIndex = 0;
            card.setAttribute('role', 'button');

            const domainStr = sanitizeDashes(concept.domain || '');
            const tagLabel = getFeedVectorLabel(vec);
            const teaser = sanitizeDashes(concept.intuitive_model || concept.summary || '');

            card.innerHTML = `
                <div class="feed-card__meta">
                    <span class="feed-card__dot feed-card__dot--${escapeHtml(vec)}" aria-hidden="true"></span>
                    <span class="feed-card__eyebrow">${escapeHtml(tagLabel)}${domainStr ? ' · ' + escapeHtml(domainStr) : ''}</span>
                </div>
                <h2 class="feed-card__title">${escapeHtml(concept.title)}</h2>
                <p class="feed-card__teaser">${escapeHtml(teaser)}</p>
                <div class="feed-card__footer">
                    <span class="feed-card__cta">${escapeHtml(t('focus_card.accept_btn'))} →</span>
                    <div class="feed-card__quick-actions">
                        <button type="button" class="feed-card__icon-btn btn-feed-spark" title="${escapeHtml(t('feed.spark_card_title'))}" aria-label="${escapeHtml(t('feed.spark_card_title'))}">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                            </svg>
                        </button>
                        <button type="button" class="feed-card__icon-btn btn-feed-dismiss" title="${escapeHtml(t('feed.dismiss_card_title'))}" aria-label="${escapeHtml(t('feed.dismiss_card_title'))}">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <line x1="18" y1="6" x2="6" y2="18"></line>
                                <line x1="6" y1="6" x2="18" y2="18"></line>
                            </svg>
                        </button>
                    </div>
                </div>
            `;

            card.addEventListener('click', (e) => {
                if (e.target.closest('.feed-card__icon-btn')) return;
                openFeedConcept(concept);
            });
            card.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    if (e.target.closest('.feed-card__icon-btn')) return;
                    e.preventDefault();
                    openFeedConcept(concept);
                }
            });

            card.querySelector('.btn-feed-spark')?.addEventListener('click', async (e) => {
                e.stopPropagation();
                try {
                    await api('POST', '/api/topics/save-to-sparks', {
                        title: concept.title,
                        domain: concept.domain || 'General',
                        summary: concept.summary || '',
                        concept_id: concept.id
                    });
                    state.sparksCount = (state.sparksCount || 0) + 1;
                    updateSparksNavBadge(state.sparksCount);
                    showToast(t('focus_card.saved_to_sparks_toast'));
                } catch (err) {
                    showToast(err.message || t('errors.server_down'));
                }
            });

            card.querySelector('.btn-feed-dismiss')?.addEventListener('click', async (e) => {
                e.stopPropagation();
                concept.feedback = -1;
                card.classList.add('feed-card--dismissing');
                setTimeout(() => card.remove(), 220);
                showToast(t('feed.disliked_toast'));
                api('POST', `/api/topics/${concept.id}/feedback`, { feedback: -1 }).catch(() => {});
            });

            grid.appendChild(card);
        });
    }

    function syncBranchBreadcrumb() {
        const btn = $('#btn-focus-branch-return');
        const titleEl = $('#focus-branch-return-title');
        if (!btn) return;
        const stack = state.focusStack || [];
        if (stack.length > 0) {
            const parent = stack[stack.length - 1];
            if (titleEl) titleEl.textContent = sanitizeDashes(parent.title || '');
            btn.hidden = false;
        } else {
            btn.hidden = true;
        }
    }

    function capitalizeTitle(str) {
        const s = sanitizeDashes((str || '').trim());
        if (!s) return '';
        const first = s.charAt(0);
        const second = s.charAt(1);
        if (first === first.toLowerCase() && first !== first.toUpperCase() && (!second || second === second.toLowerCase())) {
            return first.toUpperCase() + s.slice(1);
        }
        return s;
    }

    function extractCleanContextSnippet(el, clickedText = '') {
        if (!el) return '';
        const clone = el.cloneNode(true);
        // Convert rendered KaTeX back into clean $tex$ so .textContent never duplicates MathML + HTML (e.g. "21282^{128}2128")
        clone.querySelectorAll('.katex').forEach(kNode => {
            const ann = kNode.querySelector('annotation[encoding="application/x-tex"]');
            const tex = ann ? ann.textContent.trim() : '';
            const htmlTxt = kNode.querySelector('.katex-html')?.textContent?.trim() || '';
            const replacement = tex ? `$${tex}$` : htmlTxt;
            kNode.replaceWith(document.createTextNode(replacement));
        });
        const fullText = sanitizeDashes((clone.textContent || '').replace(/\s+/g, ' ').trim());
        if (!fullText) return '';
        if (fullText.length <= 240) return fullText;

        // Pick complete sentence(s) containing the clicked link instead of slicing mid-sentence
        const sentences = fullText.match(/[^.!?]+[.!?]+(?:\s|$)|[^.!?]+$/g) || [fullText];
        const needle = (clickedText || '').trim().toLowerCase();
        let best = sentences.find(s => needle && s.toLowerCase().includes(needle)) || sentences[0];
        best = best.trim();
        if (best.length > 260) {
            const cut = best.slice(0, 240);
            const lastSpace = cut.lastIndexOf(' ');
            best = (lastSpace > 120 ? cut.slice(0, lastSpace) : cut).replace(/[,;:\s-]+$/, '') + '...';
        }
        return best;
    }

    async function openBranchedConcept(targetTitle, contextSnippet = '') {
        const clean = capitalizeTitle(targetTitle);
        if (!clean || state.isStreaming) return;

        const prevConcept = state.concept ? { id: state.concept.id, title: state.concept.title } : null;
        const parentId = prevConcept?.id || null;
        try {
            const res = await api('POST', '/api/topics/branch', {
                title: clean,
                parent_concept_id: parentId,
                context_snippet: contextSnippet,
            });
            // Push previous topic onto return stack only when navigating to a different concept
            if (prevConcept && res.concept && res.concept.id !== prevConcept.id) {
                state.focusStack = state.focusStack || [];
                state.focusStack.push(prevConcept);
            }
            state.concept = res.concept;
            state.prompt = res.prompt;
            state.messages = res.messages || [];
            state.chips = res.chips || [];
            state.relatedConcepts = res.related_concepts || [];
            setIntroLoadingUI(Boolean(res.needs_intro));
            renderDashboard('focus');
            showView('DASHBOARD');
            if (res.needs_intro && state.concept?.id) {
                streamActiveIntro(state.concept.id);
            }
        } catch (err) {
            syncBranchBreadcrumb();
            showToast(err.message || t('errors.server_down'));
        }
    }

    async function openFeedConcept(concept) {
        if (!concept || !concept.id) return;
        state.focusStack = [];
        try {
            const res = await api('POST', `/api/topics/${concept.id}/activate`);
            state.concept = res.concept;
            state.prompt = res.prompt;
            state.messages = res.messages || [];
            state.chips = res.chips || [];
            state.relatedConcepts = res.related_concepts || [];
            setIntroLoadingUI(Boolean(res.needs_intro));
            renderDashboard('focus');
            if (res.needs_intro && state.concept?.id) {
                streamActiveIntro(state.concept.id);
            }
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        }
    }

    async function leaveActiveFocus(forceToFeed = false) {
        if (_introAbortController) {
            try { _introAbortController.abort(); } catch (_) {}
            _introAbortController = null;
        }
        setIntroLoadingUI(false);
        const leavingId = state.concept?.id;
        state.isStreaming = false;
        setRabbitHoleBusy(false);

        // If branched from a parent topic (and not forced to feed), step cleanly back to parent chat!
        if (!forceToFeed && state.focusStack && state.focusStack.length > 0) {
            const parent = state.focusStack.pop();
            if (leavingId) {
                api('POST', `/api/topics/${leavingId}/leave`).catch(() => {});
            }
            await reopenHistoryConcept(parent.id, true);
            return;
        }

        state.focusStack = [];
        state.concept = null;
        state.prompt = null;
        state.messages = [];
        state.chips = [];
        renderDashboard('discovery');
        showView('DASHBOARD');

        if (leavingId) {
            try {
                const res = await api('POST', `/api/topics/${leavingId}/leave`);
                if (res && res.proposals && Object.keys(res.proposals).length > 0) {
                    state.batchProposals = res.proposals;
                    if (!state.concept && state.view === 'DASHBOARD') {
                        renderDailyFeed();
                    }
                }
            } catch (_) {
                // Silent background save; ignore transient errors on exit
            }
        }
    }

    function syncFocusFeedbackUI() {
        const c = state.concept;
        const isBookmarked = Boolean(c && Number(c.bookmarked) === 1);
        const fb = Number(c?.feedback || 0);

        ['#btn-mobile-focus-bookmark', '#btn-focus-bookmark-desktop'].forEach(sel => {
            const btn = $(sel);
            if (!btn) return;
            btn.classList.toggle('is-active', isBookmarked);
            const star = btn.querySelector('.focus-bookmark-star');
            const lbl = btn.querySelector('.focus-bookmark-label');
            if (star) star.textContent = isBookmarked ? '★' : '☆';
            if (lbl) lbl.textContent = isBookmarked ? t('feed.saved_btn') : t('feed.save_btn');
        });

        $('#btn-focus-like')?.classList.toggle('is-active', fb === 1);
        $('#btn-focus-dislike')?.classList.toggle('is-active', fb === -1);
    }

    async function toggleFocusBookmark() {
        if (!state.concept?.id) return;
        const nextVal = !(Number(state.concept.bookmarked) === 1);
        state.concept.bookmarked = nextVal ? 1 : 0;
        syncFocusFeedbackUI();
        showToast(nextVal ? t('feed.saved_toast') : t('feed.unsaved_toast'));
        try {
            const res = await api('POST', `/api/topics/${state.concept.id}/feedback`, { bookmarked: nextVal });
            if (res.concept) state.concept = res.concept;
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        }
    }

    async function setFocusTaste(val) {
        if (!state.concept?.id) return;
        const current = Number(state.concept.feedback || 0);
        const nextVal = (current === val) ? 0 : val;
        state.concept.feedback = nextVal;
        syncFocusFeedbackUI();
        if (nextVal === 1) showToast(t('feed.liked_toast'));
        else if (nextVal === -1) showToast(t('feed.disliked_toast'));
        try {
            const res = await api('POST', `/api/topics/${state.concept.id}/feedback`, { feedback: nextVal });
            if (res.concept) state.concept = res.concept;
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        }
    }

    async function loadDailyParadox(forceRefresh = false) {
        if (state.isLoadingParadox) return;
        if (!forceRefresh && state.dailyParadox) {
            renderInlineParadox(state.dailyParadox);
            return;
        }
        const loadingEl = $('#feed-paradox-loading');
        const bodyEl = $('#feed-paradox-body');
        if (loadingEl) loadingEl.hidden = false;
        if (bodyEl) bodyEl.hidden = true;

        state.isLoadingParadox = true;
        try {
            const p = await api('GET', `/api/paradox/daily${forceRefresh ? '?refresh=true' : ''}`);
            state.dailyParadox = p;
            renderInlineParadox(p);
        } catch (_) {
            if (loadingEl) loadingEl.hidden = true;
        } finally {
            state.isLoadingParadox = false;
        }
    }

    function renderInlineParadox(p) {
        const loadingEl = $('#feed-paradox-loading');
        const bodyEl = $('#feed-paradox-body');
        const qEl = $('#feed-paradox-question');
        const optsEl = $('#feed-paradox-options');
        const revEl = $('#feed-paradox-reveal');
        if (!p || !bodyEl || !optsEl) return;

        if (loadingEl) loadingEl.hidden = true;
        bodyEl.hidden = false;
        if (revEl) revEl.hidden = true;
        if (qEl) qEl.textContent = sanitizeDashes(p.question || '');

        optsEl.innerHTML = '';
        (p.options || []).forEach((optText, idx) => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'paradox-option';
            btn.textContent = sanitizeDashes(optText);
            btn.addEventListener('click', () => {
                optsEl.querySelectorAll('.paradox-option').forEach((b, i) => {
                    b.disabled = true;
                    if (i === p.correct_index) b.classList.add('paradox-option--correct');
                    else if (i === idx) b.classList.add('paradox-option--wrong');
                });
                const vEl = $('#feed-paradox-verdict');
                if (vEl) vEl.textContent = (idx === p.correct_index) ? t('paradox.hit_label') : t('paradox.miss_label');
                const rtEl = $('#feed-paradox-reveal-title');
                if (rtEl) rtEl.textContent = sanitizeDashes(p.reveal_title || '');
                const rbEl = $('#feed-paradox-reveal-body');
                if (rbEl) rbEl.innerHTML = renderMarkdown(p.reveal_explanation || '');
                if (revEl) revEl.hidden = false;
            });
            optsEl.appendChild(btn);
        });
    }

    // ─── Dashboard 2-Stage Rendering (Editorial Daily Feed vs Focus Reader) ───
    function renderDashboard(mode = 'discovery') {
        if (state.concept && state.concept.status === 'active') {
            mode = 'focus';
        }

        const stageDiscovery = $('#dashboard-stage-discovery');
        const stageFocus = $('#dashboard-stage-focus');
        const isFocus = (mode === 'focus');

        if (isFocus) {
            if (stageDiscovery) stageDiscovery.hidden = true;
            if (stageFocus) stageFocus.hidden = false;
            const fHeroMain = $('#focus-sticky-hero');
            if (fHeroMain) fHeroMain.hidden = false;

            const fTitle = $('#focus-concept-title');
            const fDomain = $('#focus-concept-domain');
            const fInlineTitle = $('#focus-inline-title');
            const fInlineDomain = $('#focus-inline-domain');
            const fInlineHook = $('#focus-inline-hook');
            const fModel = $('#focus-concept-model');

            if (state.concept) {
                const catText = sanitizeDashes(state.concept.domain || 'General');
                const formattedDomain = catText.charAt(0).toUpperCase() + catText.slice(1).toLowerCase();
                const displayTitle = capitalizeTitle(state.concept.title);
                if (fTitle) fTitle.textContent = displayTitle;
                if (fDomain) fDomain.textContent = formattedDomain;
                if (fInlineTitle) fInlineTitle.textContent = displayTitle;
                if (fInlineDomain) fInlineDomain.textContent = formattedDomain;
                if (fInlineHook) {
                    const hookTxt = sanitizeDashes((state.concept.summary || '').trim());
                    fInlineHook.innerHTML = hookTxt ? inlineMarkdown(escapeHtml(hookTxt)) : '';
                    fInlineHook.hidden = !hookTxt;
                }
                if (fModel) {
                    const introTxt = (state.concept.intuitive_model || '').trim();
                    fModel.innerHTML = introTxt ? renderMarkdown(introTxt) : '';
                }
            }

            syncBranchBreadcrumb();
            syncFocusFeedbackUI();
            renderRabbitHole();

            document.body.setAttribute('data-vector-theme', state.concept?.source_mode || 'adjacent');
            document.body.setAttribute('data-focus-active', '');

            const mainEl = $('#main');
            if (mainEl) mainEl.scrollTop = 0;
            initFocusHeroScroll();
        } else {
            if (stageDiscovery) stageDiscovery.hidden = false;
            if (stageFocus) stageFocus.hidden = true;
            const fHeroMain = $('#focus-sticky-hero');
            if (fHeroMain) fHeroMain.hidden = true;
            document.body.removeAttribute('data-focus-active');
            document.body.setAttribute('data-vector-theme', 'adjacent');

            const hasProposals = state.batchProposals && Object.values(state.batchProposals).some(c => c && c.feedback !== -1);
            if (!hasProposals && !state.isLoadingBatch) {
                loadBatchSuggestions(false);
            } else {
                renderDailyFeed();
            }

            if (!state.dailyParadox && !state.isLoadingParadox) {
                loadDailyParadox(false);
            } else if (state.dailyParadox) {
                renderInlineParadox(state.dailyParadox);
            }
        }
    }

    // ─── Focus Hero: Scroll-Driven Cinematic Shrink & Morph Effect ───
    let _focusScrollCleanup = null;

    function initFocusHeroScroll() {
        // Clean up previous listener if any
        if (_focusScrollCleanup) {
            _focusScrollCleanup();
            _focusScrollCleanup = null;
        }

        const mainEl = $('#main');
        const stickyHero = $('#focus-sticky-hero');
        const ambientBlur = $('#ambient-focus-blur');
        const scrollCue = $('#focus-scroll-cue');
        const cockpit = $('.focus-cockpit');

        if (!mainEl || !stickyHero) return;

        // On mobile (<= 768px): clean static editorial header, zero scroll-hijacking or empty cover gap
        if (window.innerWidth <= 768) {
            return;
        }

        const PIN_TRAVEL = 600; // px of pure pinned scroll travel

        let ticking = false;
        let lastProgress = -1;

        function lerp(a, b, t) {
            return a + (b - a) * t;
        }

        const articleWrap = $('.focus-article-wrap');

        function syncMobileHeroOffset() {
            if (!articleWrap) return;
            if (window.innerWidth <= 768 && stickyHero && !stickyHero.hidden) {
                const h = stickyHero.offsetHeight || 110;
                articleWrap.style.setProperty('--mobile-hero-offset', `${Math.max(110, h + 24)}px`);
            } else {
                articleWrap.style.removeProperty('--mobile-hero-offset');
            }
        }

        function updateHeroOnScroll(force = false) {
            const isMobile = window.innerWidth <= 768;
            const travel = isMobile ? 180 : PIN_TRAVEL;
            const scrollTop = mainEl.scrollTop;
            const progress = Math.min(Math.max(scrollTop / travel, 0), 1);

            if (!force && Math.abs(progress - lastProgress) < 0.002) return;
            lastProgress = progress;

            // Ease out deceleration curve
            const eased = 1 - Math.pow(1 - progress, 2.2);

            if (isMobile) {
                syncMobileHeroOffset();
                const mobileOpacity = Math.max(1 - progress * 1.4, 0);
                if (stickyHero) {
                    stickyHero.style.opacity = mobileOpacity;
                    stickyHero.style.setProperty('--hero-progress', eased);
                    const titleEl = stickyHero.querySelector('.focus-hero__title');
                    const domainEl = stickyHero.querySelector('.focus-domain-tag');
                    if (titleEl) titleEl.style.fontSize = '';
                    if (domainEl) {
                        domainEl.style.fontSize = '';
                        domainEl.style.opacity = '';
                        domainEl.style.marginBottom = '';
                    }
                }
                if (cockpit) {
                    cockpit.style.setProperty('--hero-progress', eased);
                }
                return;
            }

            // 5. Sandwich Background Mask Opacity: 0 at start -> 1 as soon as scroll begins
            const maskOpacity = Math.min(Math.max((progress - 0.02) / 0.3, 0), 1);

            // 6. Smooth width scaling (starts at 75vw, ends at 860px)
            const maxWStart = window.innerWidth * 0.75;
            const maxWEnd = 860; // cockpit max width
            const currentMaxW = lerp(maxWStart, maxWEnd, eased);

            const cueOpacity = Math.max(1 - progress * 4, 0);
            const domainOpacity = Math.max(1 - progress * 3, 0);

            if (cockpit) {
                cockpit.style.setProperty('--hero-mask-opacity', maskOpacity);
                cockpit.style.setProperty('--hero-inner-w', `${currentMaxW}px`);
                cockpit.style.setProperty('--hero-progress', eased);
            }

            // Fade out entire hero to provide clean reading space
            const heroOpacity = Math.max(1 - progress * 1.5, 0);
            
            if (stickyHero) {
                stickyHero.style.opacity = heroOpacity;
                stickyHero.style.setProperty('--hero-cue-opacity', cueOpacity);
                stickyHero.style.setProperty('--hero-progress', eased);
                const titleEl = stickyHero.querySelector('.focus-hero__title');
                const domainEl = stickyHero.querySelector('.focus-domain-tag');
                
                if (titleEl) {
                    const startPx = Math.max(36, (window.innerWidth * 4.8) / 100);
                    const endPx = 1.8 * 16;
                    titleEl.style.fontSize = `${lerp(startPx, endPx, eased)}px`;
                }
                if (domainEl) {
                    const startDomainPx = Math.max(14, (window.innerWidth * 1.2) / 100);
                    const endDomainPx = 0.85 * 16;
                    domainEl.style.fontSize = `${lerp(startDomainPx, endDomainPx, eased)}px`;
                    domainEl.style.opacity = domainOpacity;
                    domainEl.style.marginBottom = `${lerp(0.2, 0, eased)}rem`;
                }
            }

            if (scrollCue) {
                if (cueOpacity <= 0.01) {
                    scrollCue.setAttribute('data-hidden', '');
                } else {
                    scrollCue.removeAttribute('data-hidden');
                }
            }

            // Move title to topbar when fully scrolled
            const topbarDate = $('#topbar-date');
            if (topbarDate) {
                if (progress > 0.8 && state.concept && state.concept.status === 'active') {
                    if (topbarDate.textContent !== state.concept.title) {
                        topbarDate.style.opacity = '0';
                        setTimeout(() => {
                            topbarDate.textContent = state.concept.title;
                            topbarDate.style.color = 'var(--vector-accent)';
                            topbarDate.style.fontWeight = '700';
                            topbarDate.style.opacity = '1';
                        }, 150);
                    }
                } else {
                    if (topbarDate.style.color === 'var(--vector-accent)') {
                        topbarDate.style.opacity = '0';
                        setTimeout(() => {
                            updateGreetingAndDates();
                            topbarDate.style.color = '';
                            topbarDate.style.fontWeight = '';
                            topbarDate.style.opacity = '1';
                        }, 150);
                    }
                }
            }
        }

        function onScroll() {
            if (!ticking) {
                requestAnimationFrame(() => {
                    updateHeroOnScroll();
                    ticking = false;
                });
                ticking = true;
            }
        }

        function onResize() {
            syncMobileHeroOffset();
            updateHeroOnScroll(true);
        }

        // Initial render at scroll=0
        requestAnimationFrame(() => {
            syncMobileHeroOffset();
            updateHeroOnScroll(true);
        });

        mainEl.addEventListener('scroll', onScroll, { passive: true });
        window.addEventListener('resize', onResize, { passive: true });

        // Cleanup function
        _focusScrollCleanup = () => {
            mainEl.removeEventListener('scroll', onScroll);
            window.removeEventListener('resize', onResize);
            if (articleWrap) {
                articleWrap.style.removeProperty('--mobile-hero-offset');
            }
            if (cockpit) {
                cockpit.style.removeProperty('--hero-mask-opacity');
                cockpit.style.removeProperty('--hero-inner-w');
            }
            if (stickyHero) {
                stickyHero.style.opacity = '';
                stickyHero.style.removeProperty('--hero-cue-opacity');
                const titleEl = stickyHero.querySelector('.focus-hero__title');
                const domainEl = stickyHero.querySelector('.focus-domain-tag');
                if (titleEl) titleEl.style.fontSize = '';
                if (domainEl) {
                    domainEl.style.fontSize = '';
                    domainEl.style.opacity = '';
                }
            }
            if (scrollCue) scrollCue.removeAttribute('data-hidden');
        };
    }

    // ─── Knowledge Constellation Canvas (Force-Directed, Pinch/Pan/Zoom & Collision-Free Labels) ───
    let constellationAnimationId = null;
    let constellationCleanup = null;

    function getDomainStarColor(domain) {
        const d = (domain || '').toLowerCase();
        if (d.includes('matemat') || d.includes('statyst')) return '#818cf8';
        if (d.includes('krypto') || d.includes('bezpiecz')) return '#38bdf8';
        if (d.includes('sztuczn') || d.includes('ai') || d.includes('informat')) return '#a78bfa';
        if (d.includes('fizyk') || d.includes('inżynier') || d.includes('inzynier')) return '#fbbf24';
        if (d.includes('psycholog') || d.includes('neuro') || d.includes('biolog')) return '#34d399';
        if (d.includes('ryzyk') || d.includes('ekonom') || d.includes('gier')) return '#fb7185';
        if (d.includes('inkursj')) return '#f472b6';
        return '#818cf8';
    }

    async function renderConstellation() {
        const canvas = $('#constellation-canvas');
        const emptyEl = $('#constellation-empty');
        const subtitleEl = $('#constellation-subtitle');
        const nodeCard = $('#constellation-node-card');
        if (!canvas) return;
        if (nodeCard) nodeCard.hidden = true;

        try {
            const data = await api('GET', '/api/graph');
            const nodes = data.nodes || [];
            const links = data.links || [];

            if (subtitleEl) {
                subtitleEl.textContent = t('constellation.nodes_count', { n: nodes.length });
            }

            if (nodes.length === 0) {
                if (emptyEl) emptyEl.hidden = false;
                canvas.hidden = true;
                return;
            }

            if (emptyEl) emptyEl.hidden = true;
            canvas.hidden = false;

            initConstellationSimulation(canvas, nodes, links);
        } catch (err) {
            console.error('Failed to load constellation graph:', err);
        }
    }

    function initConstellationSimulation(canvas, rawNodes, rawLinks) {
        if (constellationAnimationId) cancelAnimationFrame(constellationAnimationId);
        if (typeof constellationCleanup === 'function') {
            constellationCleanup();
            constellationCleanup = null;
        }

        const ctx = canvas.getContext('2d');
        const container = canvas.parentElement;
        const rect = container.getBoundingClientRect();
        const width = Math.max(rect.width, 280);
        const height = Math.max(rect.height, 280);
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const nodeCard = $('#constellation-node-card');
        const nodeDomainEl = $('#constellation-node-domain');
        const nodeLinksEl = $('#constellation-node-links');
        const nodeTitleEl = $('#constellation-node-title');
        const openBtn = $('#btn-constellation-open-node');
        const resetBtn = $('#btn-constellation-reset');
        const hintEl = $('#constellation-hint');
        if (hintEl) hintEl.style.opacity = '1';

        // Build adjacency map & degree count
        const adj = new Map();
        rawNodes.forEach(n => adj.set(n.id, new Set()));
        const links = rawLinks.filter(l => adj.has(l.source) && adj.has(l.target));
        links.forEach(l => {
            adj.get(l.source).add(l.target);
            adj.get(l.target).add(l.source);
        });

        // Initialize well-spaced positions in world space centered at (0, 0)
        const spread = Math.max(150, Math.sqrt(rawNodes.length) * 62);
        const nodes = rawNodes.map((n, i) => {
            const goldenAngle = i * 2.3999632;
            const r = spread * Math.sqrt((i + 0.5) / Math.max(rawNodes.length, 1));
            const deg = adj.get(n.id)?.size || 0;
            return {
                ...n,
                title: capitalizeTitle(n.title),
                degree: deg,
                color: getDomainStarColor(n.domain),
                radius: Math.min(10.5, 4.6 + Math.sqrt(deg) * 1.65 + (n.bookmarked ? 1.2 : 0)),
                x: Math.cos(goldenAngle) * r,
                y: Math.sin(goldenAngle) * r,
                vx: 0,
                vy: 0,
            };
        });
        const nodeMap = new Map(nodes.map(n => [n.id, n]));

        // Pre-warm force-directed layout synchronously (90 ticks) so it opens ALREADY clean & organized!
        function stepPhysics(alpha) {
            const repelStrength = 2600;
            const springLen = 88;
            const springK = 0.042;
            const gravityK = 0.012;

            for (let i = 0; i < nodes.length; i++) {
                const a = nodes[i];
                for (let j = i + 1; j < nodes.length; j++) {
                    const b = nodes[j];
                    let dx = b.x - a.x;
                    let dy = b.y - a.y;
                    let distSq = dx * dx + dy * dy;
                    if (distSq < 1) {
                        dx = (Math.random() - 0.5) * 2;
                        dy = (Math.random() - 0.5) * 2;
                        distSq = dx * dx + dy * dy;
                    }
                    const dist = Math.sqrt(distSq);
                    const force = (repelStrength / Math.max(distSq, 140)) * alpha;
                    const fx = (dx / dist) * force;
                    const fy = (dy / dist) * force;
                    a.vx -= fx;
                    a.vy -= fy;
                    b.vx += fx;
                    b.vy += fy;
                }
            }

            for (let k = 0; k < links.length; k++) {
                const l = links[k];
                const a = nodeMap.get(l.source);
                const b = nodeMap.get(l.target);
                if (!a || !b) continue;
                const dx = b.x - a.x;
                const dy = b.y - a.y;
                const dist = Math.sqrt(dx * dx + dy * dy) || 1;
                const targetLen = l.bridge_type === 'branch' ? 74 : springLen;
                const pull = (dist - targetLen) * springK * alpha;
                const fx = (dx / dist) * pull;
                const fy = (dy / dist) * pull;
                a.vx += fx;
                a.vy += fy;
                b.vx -= fx;
                b.vy -= fy;
            }

            for (let i = 0; i < nodes.length; i++) {
                const n = nodes[i];
                n.vx += (-n.x * gravityK) * alpha;
                n.vy += (-n.y * gravityK) * alpha;
                n.vx *= 0.84;
                n.vy *= 0.84;
                n.x += n.vx;
                n.y += n.vy;
            }
        }

        for (let tTick = 0; tTick < 95; tTick++) {
            stepPhysics(Math.max(0.15, 1 - tTick / 110));
        }

        // Camera state (world -> screen: sx = width/2 + (wx + cam.x) * cam.scale)
        const cam = { x: 0, y: 0, scale: 1 };
        let selectedNode = null;
        let simEnergy = 0.25;

        function fitToView() {
            if (nodes.length === 0) return;
            let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
            nodes.forEach(n => {
                if (n.x < minX) minX = n.x;
                if (n.x > maxX) maxX = n.x;
                if (n.y < minY) minY = n.y;
                if (n.y > maxY) maxY = n.y;
            });
            const spanX = Math.max(120, maxX - minX + 110);
            const spanY = Math.max(120, maxY - minY + 110);
            cam.scale = Math.max(0.45, Math.min(1.35, Math.min(width / spanX, height / spanY)));
            cam.x = -(minX + maxX) / 2;
            cam.y = -(minY + maxY) / 2;
        }
        fitToView();

        function worldToScreen(wx, wy) {
            return {
                x: width / 2 + (wx + cam.x) * cam.scale,
                y: height / 2 + (wy + cam.y) * cam.scale,
            };
        }

        function screenToWorld(sx, sy) {
            return {
                x: (sx - width / 2) / cam.scale - cam.x,
                y: (sy - height / 2) / cam.scale - cam.y,
            };
        }

        function selectNode(node) {
            selectedNode = node || null;
            if (hintEl && selectedNode) hintEl.style.opacity = '0';
            if (!nodeCard) return;
            if (!selectedNode) {
                nodeCard.hidden = true;
                return;
            }
            if (nodeDomainEl) {
                nodeDomainEl.textContent = sanitizeDashes(selectedNode.domain || 'General');
                nodeDomainEl.style.color = selectedNode.color;
            }
            if (nodeLinksEl) {
                nodeLinksEl.textContent = t('constellation.connections_count', { n: selectedNode.degree });
            }
            if (nodeTitleEl) nodeTitleEl.textContent = selectedNode.title;
            nodeCard.hidden = false;
        }

        const onOpenClick = () => {
            if (selectedNode && selectedNode.id) {
                const targetId = selectedNode.id;
                selectNode(null);
                reopenHistoryConcept(targetId);
            }
        };
        const onResetClick = () => {
            selectNode(null);
            fitToView();
        };
        openBtn?.addEventListener('click', onOpenClick);
        resetBtn?.addEventListener('click', onResetClick);

        // Pointer + Touch Pinch/Pan/Tap controls
        let isDragging = false;
        let dragMoved = false;
        let lastX = 0;
        let lastY = 0;
        let pinchDist = 0;
        let pinchMid = { x: 0, y: 0 };

        function findNodeAtScreen(sx, sy) {
            const w = screenToWorld(sx, sy);
            const hitPad = 18 / cam.scale;
            let best = null;
            let bestD = Infinity;
            for (const n of nodes) {
                const dx = n.x - w.x;
                const dy = n.y - w.y;
                const d = Math.sqrt(dx * dx + dy * dy);
                if (d <= n.radius + hitPad && d < bestD) {
                    best = n;
                    bestD = d;
                }
            }
            return best;
        }

        function getCanvasCoords(clientX, clientY) {
            const r = canvas.getBoundingClientRect();
            return { x: clientX - r.left, y: clientY - r.top };
        }

        function zoomAt(factor, sx, sy) {
            const before = screenToWorld(sx, sy);
            cam.scale = Math.max(0.4, Math.min(3.2, cam.scale * factor));
            const after = screenToWorld(sx, sy);
            cam.x += after.x - before.x;
            cam.y += after.y - before.y;
            if (hintEl) hintEl.style.opacity = '0';
        }

        const onMouseDown = (e) => {
            isDragging = true;
            dragMoved = false;
            lastX = e.clientX;
            lastY = e.clientY;
        };
        const onMouseMove = (e) => {
            if (!isDragging) return;
            const dx = e.clientX - lastX;
            const dy = e.clientY - lastY;
            if (Math.abs(dx) + Math.abs(dy) > 3) dragMoved = true;
            cam.x += dx / cam.scale;
            cam.y += dy / cam.scale;
            lastX = e.clientX;
            lastY = e.clientY;
            if (dragMoved && hintEl) hintEl.style.opacity = '0';
        };
        const onMouseUp = (e) => {
            if (!isDragging) return;
            isDragging = false;
            if (!dragMoved) {
                const p = getCanvasCoords(e.clientX, e.clientY);
                selectNode(findNodeAtScreen(p.x, p.y));
            }
        };
        const onWheel = (e) => {
            e.preventDefault();
            const p = getCanvasCoords(e.clientX, e.clientY);
            const factor = e.deltaY < 0 ? 1.12 : 0.89;
            zoomAt(factor, p.x, p.y);
        };

        const onTouchStart = (e) => {
            if (e.touches.length === 1) {
                isDragging = true;
                dragMoved = false;
                lastX = e.touches[0].clientX;
                lastY = e.touches[0].clientY;
                pinchDist = 0;
            } else if (e.touches.length === 2) {
                isDragging = false;
                dragMoved = true;
                const dx = e.touches[1].clientX - e.touches[0].clientX;
                const dy = e.touches[1].clientY - e.touches[0].clientY;
                pinchDist = Math.hypot(dx, dy) || 1;
                pinchMid = getCanvasCoords(
                    (e.touches[0].clientX + e.touches[1].clientX) / 2,
                    (e.touches[0].clientY + e.touches[1].clientY) / 2
                );
            }
        };
        const onTouchMove = (e) => {
            if (e.touches.length === 1 && isDragging) {
                e.preventDefault();
                const dx = e.touches[0].clientX - lastX;
                const dy = e.touches[0].clientY - lastY;
                if (Math.abs(dx) + Math.abs(dy) > 4) dragMoved = true;
                cam.x += dx / cam.scale;
                cam.y += dy / cam.scale;
                lastX = e.touches[0].clientX;
                lastY = e.touches[0].clientY;
                if (dragMoved && hintEl) hintEl.style.opacity = '0';
            } else if (e.touches.length === 2 && pinchDist > 0) {
                e.preventDefault();
                const dx = e.touches[1].clientX - e.touches[0].clientX;
                const dy = e.touches[1].clientY - e.touches[0].clientY;
                const newDist = Math.hypot(dx, dy) || 1;
                const mid = getCanvasCoords(
                    (e.touches[0].clientX + e.touches[1].clientX) / 2,
                    (e.touches[0].clientY + e.touches[1].clientY) / 2
                );
                zoomAt(newDist / pinchDist, mid.x, mid.y);
                pinchDist = newDist;
                pinchMid = mid;
            }
        };
        const onTouchEnd = (e) => {
            if (e.touches.length === 0) {
                if (isDragging && !dragMoved && e.changedTouches.length > 0) {
                    const p = getCanvasCoords(e.changedTouches[0].clientX, e.changedTouches[0].clientY);
                    selectNode(findNodeAtScreen(p.x, p.y));
                }
                isDragging = false;
                pinchDist = 0;
            }
        };

        canvas.addEventListener('mousedown', onMouseDown);
        window.addEventListener('mousemove', onMouseMove);
        window.addEventListener('mouseup', onMouseUp);
        canvas.addEventListener('wheel', onWheel, { passive: false });
        canvas.addEventListener('touchstart', onTouchStart, { passive: true });
        canvas.addEventListener('touchmove', onTouchMove, { passive: false });
        canvas.addEventListener('touchend', onTouchEnd);

        constellationCleanup = () => {
            openBtn?.removeEventListener('click', onOpenClick);
            resetBtn?.removeEventListener('click', onResetClick);
            canvas.removeEventListener('mousedown', onMouseDown);
            window.removeEventListener('mousemove', onMouseMove);
            window.removeEventListener('mouseup', onMouseUp);
            canvas.removeEventListener('wheel', onWheel);
            canvas.removeEventListener('touchstart', onTouchStart);
            canvas.removeEventListener('touchmove', onTouchMove);
            canvas.removeEventListener('touchend', onTouchEnd);
        };

        function truncateLabel(title, maxChars) {
            if (title.length <= maxChars) return title;
            return title.slice(0, maxChars - 1).trimEnd() + '…';
        }

        function draw() {
            if (simEnergy > 0.015) {
                stepPhysics(simEnergy);
                simEnergy *= 0.96;
            }

            ctx.clearRect(0, 0, width, height);

            const selectedId = selectedNode ? selectedNode.id : null;
            const neighborSet = selectedId ? (adj.get(selectedId) || new Set()) : null;

            // 1. Draw glowing bridge lines
            for (const l of links) {
                const src = nodeMap.get(l.source);
                const tgt = nodeMap.get(l.target);
                if (!src || !tgt) continue;
                const a = worldToScreen(src.x, src.y);
                const b = worldToScreen(tgt.x, tgt.y);
                const isHighlighted = selectedId && (l.source === selectedId || l.target === selectedId);

                if (selectedId && !isHighlighted) {
                    ctx.strokeStyle = 'rgba(129, 140, 248, 0.06)';
                    ctx.lineWidth = 0.8;
                } else if (isHighlighted) {
                    ctx.strokeStyle = selectedNode.color;
                    ctx.globalAlpha = 0.72;
                    ctx.lineWidth = 1.8;
                } else {
                    ctx.strokeStyle = l.bridge_type === 'branch'
                        ? 'rgba(167, 139, 250, 0.34)'
                        : 'rgba(129, 140, 248, 0.22)';
                    ctx.lineWidth = l.bridge_type === 'branch' ? 1.35 : 1.05;
                }
                ctx.beginPath();
                ctx.moveTo(a.x, a.y);
                ctx.lineTo(b.x, b.y);
                ctx.stroke();
                ctx.globalAlpha = 1;
            }

            // 2. Draw glowing stars
            for (const node of nodes) {
                const p = worldToScreen(node.x, node.y);
                if (p.x < -40 || p.x > width + 40 || p.y < -40 || p.y > height + 40) continue;

                const isSel = selectedId === node.id;
                const isNbr = Boolean(neighborSet && neighborSet.has(node.id));
                const dimmed = Boolean(selectedId && !isSel && !isNbr);
                const r = Math.max(3.5, node.radius * Math.min(1.25, Math.max(0.8, Math.sqrt(cam.scale))));

                ctx.globalAlpha = dimmed ? 0.16 : 1;

                if (isSel || node.bookmarked) {
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, r + 4.5, 0, 2 * Math.PI);
                    ctx.strokeStyle = node.color;
                    ctx.lineWidth = isSel ? 1.8 : 1.1;
                    ctx.stroke();
                }

                ctx.beginPath();
                ctx.arc(p.x, p.y, r, 0, 2 * Math.PI);
                ctx.fillStyle = node.color;
                ctx.shadowColor = node.color;
                ctx.shadowBlur = isSel ? 18 : (dimmed ? 0 : 10);
                ctx.fill();
                ctx.shadowBlur = 0;
                ctx.globalAlpha = 1;
            }

            // 3. Obsidian-style collision-culled labels (zero overlapping text soup!)
            const prioritized = [...nodes].sort((a, b) => {
                const pa = (selectedId === a.id ? 1000 : 0) + (neighborSet?.has(a.id) ? 500 : 0) + a.degree * 10 + (a.bookmarked ? 25 : 0);
                const pb = (selectedId === b.id ? 1000 : 0) + (neighborSet?.has(b.id) ? 500 : 0) + b.degree * 10 + (b.bookmarked ? 25 : 0);
                return pb - pa;
            });

            const placedBoxes = [];
            const maxChars = cam.scale >= 1.55 ? 36 : (cam.scale >= 1.05 ? 24 : 18);

            ctx.textAlign = 'center';
            ctx.textBaseline = 'top';

            for (const node of prioritized) {
                const p = worldToScreen(node.x, node.y);
                if (p.x < 12 || p.x > width - 12 || p.y < 12 || p.y > height - 24) continue;

                const isSel = selectedId === node.id;
                const isNbr = Boolean(neighborSet && neighborSet.has(node.id));
                if (selectedId && !isSel && !isNbr) continue;

                const label = isSel ? truncateLabel(node.title, 40) : truncateLabel(node.title, maxChars);
                const fontSize = isSel ? 12 : 10.5;
                ctx.font = `${isSel ? '600' : '500'} ${fontSize}px -apple-system, BlinkMacSystemFont, Inter, sans-serif`;

                const textW = ctx.measureText(label).width;
                const r = Math.max(3.5, node.radius * Math.min(1.25, Math.max(0.8, Math.sqrt(cam.scale))));
                const lx = p.x;
                const ly = p.y + r + 5;
                const box = {
                    x1: lx - textW / 2 - 6,
                    y1: ly - 3,
                    x2: lx + textW / 2 + 6,
                    y2: ly + fontSize + 5,
                };

                const collides = placedBoxes.some(b =>
                    !(box.x2 < b.x1 || box.x1 > b.x2 || box.y2 < b.y1 || box.y1 > b.y2)
                );
                if (collides && !isSel) continue;
                placedBoxes.push(box);

                ctx.lineWidth = 3.5;
                ctx.strokeStyle = 'rgba(10, 10, 18, 0.88)';
                ctx.strokeText(label, lx, ly);

                ctx.fillStyle = isSel ? '#ffffff' : (isNbr ? 'rgba(241, 240, 247, 0.92)' : 'rgba(228, 227, 238, 0.78)');
                ctx.fillText(label, lx, ly);
            }

            constellationAnimationId = requestAnimationFrame(draw);
        }

        draw();
    }

    // ─── History Archive (with All / Saved filter) ───
    function renderHistoryList() {
        const listEl = $('#history-list');
        const emptyEl = $('#history-empty');
        if (!listEl) return;
        listEl.innerHTML = '';

        const filtered = (state.historyItems || []).filter(item =>
            state.historyFilter === 'saved' ? Number(item.bookmarked) === 1 : true
        );

        if (filtered.length === 0) {
            if (emptyEl) {
                emptyEl.textContent = state.historyFilter === 'saved' ? t('history.empty_saved') : t('history.empty');
                emptyEl.hidden = false;
            }
            return;
        }
        if (emptyEl) emptyEl.hidden = true;

        filtered.forEach(item => {
            const card = document.createElement('div');
            card.className = 'history-card history-card--interactive';
            const starHtml = Number(item.bookmarked) === 1 ? '<span class="history-card__star" aria-label="Saved">★</span>' : '';
            const essenceHtml = item.essence
                ? `<p class="history-card__essence">${escapeHtml(item.essence)}</p>`
                : `<p style="font-size: var(--fs-sm); color: var(--text-secondary); margin: 0;">${escapeHtml(item.summary || '')}</p>`;
            card.innerHTML = `
                <div class="history-card__main">
                    <div style="display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; width: 100%;">
                        <h4 class="history-card__title">${starHtml}${escapeHtml(item.title)}</h4>
                        <span class="domain-tag">${escapeHtml(item.domain || 'General')}</span>
                    </div>
                    ${essenceHtml}
                    <div class="history-card__footer">
                        <span class="history-card__date">${item.mastered_at ? new Date(item.mastered_at).toLocaleDateString() : ''}</span>
                        <span style="font-size: 0.78rem; color: var(--vector-accent-light); font-weight: 600;">${escapeHtml(t('history.open_thread'))} →</span>
                    </div>
                </div>
            `;
            card.addEventListener('click', () => reopenHistoryConcept(item.id));
            listEl.appendChild(card);
        });
    }

    async function loadHistoryArchive() {
        try {
            const data = await api('GET', '/api/history?limit=100');
            state.historyItems = data.items || [];
            renderHistoryList();
        } catch (err) {
            console.error('Failed to load history:', err);
        }
    }

    function openFocusContextModal() {
        const bd = $('#focus-context-modal-backdrop');
        if (bd) bd.hidden = false;
    }

    function closeFocusContextModal() {
        const bd = $('#focus-context-modal-backdrop');
        if (bd) bd.hidden = true;
    }

    // ─── Built-in Rabbit-Hole Exploration Thread (Streaming SSE) ───
    function renderRabbitHole() {
        const threadEl = $('#rabbit-hole-thread');
        const chipsEl = $('#rabbit-hole-chips');
        const relStrip = $('#focus-related-strip');
        const relPills = $('#focus-related-pills');
        const essCard = $('#focus-essence-card');
        const essText = $('#focus-essence-text');

        // 1. Related RAG concepts & Saved Essence (tucked inside subtle '...' Context Sheet!)
        const related = state.relatedConcepts || [];
        const hasRelated = related.length > 0;
        if (relStrip && relPills) {
            if (hasRelated) {
                relStrip.hidden = false;
                relPills.innerHTML = '';
                related.forEach(rc => {
                    const pill = document.createElement('button');
                    pill.type = 'button';
                    pill.className = 'related-pill';
                    pill.textContent = capitalizeTitle(rc.title);
                    pill.addEventListener('click', () => {
                        closeFocusContextModal();
                        if (!state.isStreaming) {
                            const promptText = langCode === 'pl'
                                ? `Jak to się łączy z "${rc.title}"?`
                                : `How does this connect to "${rc.title}"?`;
                            sendRabbitHoleTurn(promptText, 'free');
                        }
                    });
                    relPills.appendChild(pill);
                });
            } else {
                relStrip.hidden = true;
            }
        }

        const ess = (state.concept?.essence || '').trim();
        const hasEssence = Boolean(ess);
        if (essCard && essText) {
            if (hasEssence) {
                essCard.hidden = false;
                essText.textContent = sanitizeDashes(ess);
            } else {
                essCard.hidden = true;
            }
        }

        const hasContext = hasRelated || hasEssence;
        const ctxMobileBtn = $('#btn-focus-context-mobile');
        const ctxDesktopBtn = $('#btn-focus-context-desktop');
        if (ctxMobileBtn) ctxMobileBtn.hidden = !hasContext;
        if (ctxDesktopBtn) ctxDesktopBtn.hidden = !hasContext;

        // 3. Messages thread
        if (threadEl) {
            threadEl.innerHTML = '';
            const msgs = state.messages || [];
            if (msgs.length === 0) {
                threadEl.innerHTML = `<p class="rh-empty-hint">${escapeHtml(t('chat.empty_thread_hint'))}</p>`;
            } else {
                msgs.forEach(m => {
                    threadEl.appendChild(buildRabbitHoleMsgEl(m.role, m.content));
                });
            }
        }

        // 4. Contextual 1-tap follow-up chips & subtle divider visibility
        renderRabbitHoleChips(state.chips || []);
        updateRabbitHoleDividerVisibility();
    }

    function updateRabbitHoleDividerVisibility() {
        const divider = document.querySelector('#rabbit-hole-section .rh-section-divider');
        if (!divider) return;
        const hasMsgs = (state.messages || []).length > 0;
        const hasChips = (state.chips || []).filter(Boolean).length > 0 && !state.isStreaming;
        divider.hidden = !(hasMsgs || hasChips);
    }

    function buildRabbitHoleMsgEl(role, content, streaming = false) {
        const wrap = document.createElement('div');
        wrap.className = `rh-msg rh-msg--${role}`;

        const bubble = document.createElement('div');
        bubble.className = 'rh-msg__bubble';
        if (role === 'user') {
            bubble.textContent = sanitizeDashes(content);
        } else {
            bubble.innerHTML = renderMarkdown(content) + (streaming ? '<span class="rh-streaming-cursor"></span>' : '');
        }
        wrap.appendChild(bubble);

        if (role === 'assistant' && !streaming && content.trim()) {
            const footer = document.createElement('div');
            footer.className = 'rh-msg__footer';
            const saveBtn = document.createElement('button');
            saveBtn.type = 'button';
            saveBtn.className = 'rh-save-spark-btn';
            saveBtn.textContent = `✦ ${t('chat.save_spark_btn')}`;
            saveBtn.addEventListener('click', async () => {
                const snippet = content.replace(/[#*_`]/g, '').trim().slice(0, 180);
                try {
                    await api('POST', '/api/sparks', {
                        text: `${state.concept?.title || ''}: ${snippet}`,
                        parent_concept_id: state.concept?.id || null
                    });
                    state.sparksCount = (state.sparksCount || 0) + 1;
                    updateSparksNavBadge(state.sparksCount);
                    showToast(t('chat.saved_spark_toast'));
                } catch (err) {
                    showToast(err.message || t('errors.server_down'));
                }
            });
            footer.appendChild(saveBtn);
            wrap.appendChild(footer);
        }

        return wrap;
    }

    function thinkingIndicatorHtml() {
        return `<div class="rh-thinking-pill"><span>${escapeHtml(t('chat.thinking'))}</span><span class="rh-dots" aria-hidden="true"><span></span><span></span><span></span></span></div>`;
    }

    async function streamActiveIntro(conceptId) {
        if (!conceptId) return;
        const modelEl = $('#focus-concept-model');
        if (!modelEl) return;

        if (_introAbortController) {
            try { _introAbortController.abort(); } catch (_) {}
        }
        const controller = new AbortController();
        _introAbortController = controller;

        setIntroLoadingUI(true);
        setRabbitHoleBusy(true);
        modelEl.innerHTML = thinkingIndicatorHtml();

        let acc = '';
        let lastRender = 0;

        try {
            const token = localStorage.getItem('curiosity_token');
            const res = await fetch(`/api/topics/${conceptId}/intro/stream`, {
                method: 'POST',
                signal: controller.signal,
                headers: {
                    'Accept': 'text/event-stream',
                    ...(token ? { 'Authorization': `Bearer ${token}` } : {})
                }
            });

            if (!res.ok) {
                throw new Error(`Intro stream failed (${res.status})`);
            }

            const reader = res.body.getReader();
            const decoder = new TextDecoder();
            let sseBuf = '';
            let finalChips = [];

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                if (controller.signal.aborted || state.concept?.id !== conceptId) return;
                sseBuf += decoder.decode(value, { stream: true });

                const frames = sseBuf.split('\n\n');
                sseBuf = frames.pop() || '';

                for (const frame of frames) {
                    let evName = 'message';
                    let dataLine = '';
                    for (const line of frame.split('\n')) {
                        if (line.startsWith('event:')) evName = line.slice(6).trim();
                        else if (line.startsWith('data:')) dataLine += line.slice(5).trim();
                    }
                    if (!dataLine) continue;
                    let payload = null;
                    try { payload = JSON.parse(dataLine); } catch (_) { continue; }

                    if (evName === 'delta' && payload.delta) {
                        acc += payload.delta;
                        const now = performance.now();
                        if (now - lastRender > 55) {
                            lastRender = now;
                            modelEl.innerHTML = renderMarkdown(acc) + '<span class="rh-streaming-cursor"></span>';
                        }
                    } else if (evName === 'done') {
                        if (payload.concept) {
                            state.concept = payload.concept;
                            if (payload.concept.intuitive_model) acc = payload.concept.intuitive_model;
                        }
                        if (Array.isArray(payload.chips)) finalChips = payload.chips;
                        if (Array.isArray(payload.related_concepts)) state.relatedConcepts = payload.related_concepts;
                    } else if (evName === 'error') {
                        throw new Error(payload.error || t('errors.server_down'));
                    }
                }
            }

            if (controller.signal.aborted || state.concept?.id !== conceptId) return;
            modelEl.innerHTML = renderMarkdown(acc || state.concept?.summary || '');
            state.chips = finalChips;
            state.isStreaming = false;
            setIntroLoadingUI(false);
            renderRabbitHole();
        } catch (err) {
            if (err && err.name === 'AbortError') return;
            if (state.concept?.id !== conceptId) return;
            modelEl.innerHTML = renderMarkdown(state.concept?.summary || '');
            setIntroLoadingUI(false);
            showToast(err.message || t('errors.server_down'));
        } finally {
            if (_introAbortController === controller) {
                _introAbortController = null;
                setRabbitHoleBusy(false);
                updateRabbitHoleDividerVisibility();
            }
        }
    }

    function renderRabbitHoleChips(chips) {
        const chipsEl = $('#rabbit-hole-chips');
        if (!chipsEl) return;
        chipsEl.innerHTML = '';
        const list = (chips || []).filter(Boolean);
        chipsEl.hidden = Boolean(state.isStreaming) || list.length === 0;
        list.forEach(chipText => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'rh-chip';
            btn.disabled = Boolean(state.isStreaming);
            btn.textContent = sanitizeDashes(chipText);
            btn.addEventListener('click', () => {
                if (!state.isStreaming) {
                    sendRabbitHoleTurn(chipText, 'free');
                }
            });
            chipsEl.appendChild(btn);
        });
        updateRabbitHoleDividerVisibility();
    }

    function setRabbitHoleBusy(busy) {
        state.isStreaming = busy;
        const sendBtn = $('#btn-rabbit-hole-send');
        const inputEl = $('#rabbit-hole-input');
        const chipsEl = $('#rabbit-hole-chips');
        if (sendBtn) {
            sendBtn.disabled = busy;
            sendBtn.classList.toggle('loading', busy);
        }
        if (inputEl) inputEl.disabled = busy;
        if (chipsEl) {
            chipsEl.hidden = busy || !(state.chips && state.chips.length > 0);
            chipsEl.querySelectorAll('.rh-chip').forEach(b => {
                b.disabled = busy;
            });
        }
    }

    async function sendRabbitHoleTurn(userText, mode = 'free', displayOverride = null, skipUserBubble = false) {
        if (!state.concept || state.isStreaming) return;
        const text = (userText || '').trim();
        if (!text && mode === 'free') return;

        const threadEl = $('#rabbit-hole-thread');
        const mainEl = $('#main');
        const inputEl = $('#rabbit-hole-input');
        if (inputEl) inputEl.value = '';

        // Remove empty hint if present
        const emptyHint = threadEl?.querySelector('.rh-empty-hint');
        if (emptyHint) emptyHint.remove();

        const shownUser = displayOverride || text;
        if (threadEl && shownUser && !skipUserBubble) {
            threadEl.appendChild(buildRabbitHoleMsgEl('user', shownUser));
        }

        const assistantEl = buildRabbitHoleMsgEl('assistant', '', true);
        const assistantBubble = assistantEl.querySelector('.rh-msg__bubble');
        if (assistantBubble) assistantBubble.innerHTML = thinkingIndicatorHtml();
        if (threadEl) {
            threadEl.appendChild(assistantEl);
            if (mainEl) mainEl.scrollTop = mainEl.scrollHeight;
        }

        setRabbitHoleBusy(true);
        let acc = '';
        let lastRender = 0;

        try {
            const token = localStorage.getItem('curiosity_token');
            const res = await fetch(`/api/topics/${state.concept.id}/chat/stream`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...(token ? { 'Authorization': `Bearer ${token}` } : {})
                },
                body: JSON.stringify({ message: text, mode })
            });

            if (!res.ok) {
                let errMsg = `Error (${res.status})`;
                try {
                    const d = await res.json();
                    errMsg = d.error || d.detail || errMsg;
                } catch (_) {}
                throw new Error(errMsg);
            }

            const reader = res.body.getReader();
            const decoder = new TextDecoder();
            let sseBuf = '';
            let finalChips = state.chips || [];

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                sseBuf += decoder.decode(value, { stream: true });

                const frames = sseBuf.split('\n\n');
                sseBuf = frames.pop() || '';

                for (const frame of frames) {
                    let evName = 'message';
                    let dataLine = '';
                    for (const line of frame.split('\n')) {
                        if (line.startsWith('event:')) evName = line.slice(6).trim();
                        else if (line.startsWith('data:')) dataLine += line.slice(5).trim();
                    }
                    if (!dataLine) continue;
                    let payload = null;
                    try { payload = JSON.parse(dataLine); } catch (_) { continue; }

                    if (evName === 'delta' && payload.delta) {
                        acc += payload.delta;
                        const now = performance.now();
                        if (now - lastRender > 65) {
                            lastRender = now;
                            if (assistantBubble) {
                                assistantBubble.innerHTML = renderMarkdown(acc) + '<span class="rh-streaming-cursor"></span>';
                            }
                            if (mainEl && (mainEl.scrollHeight - mainEl.scrollTop - mainEl.clientHeight) < 160) {
                                mainEl.scrollTop = mainEl.scrollHeight;
                            }
                        }
                    } else if (evName === 'done') {
                        if (payload.message?.content) acc = payload.message.content;
                        if (Array.isArray(payload.chips)) finalChips = payload.chips;
                        if (Array.isArray(payload.related_concepts)) state.relatedConcepts = payload.related_concepts;
                    } else if (evName === 'error') {
                        throw new Error(payload.error || t('errors.server_down'));
                    }
                }
            }

            state.messages = state.messages || [];
            state.messages.push({ role: 'user', content: shownUser });
            state.messages.push({ role: 'assistant', content: acc, chips: finalChips });
            state.chips = finalChips;

            // Replace streaming element cleanly with final element + Save-as-Spark footer
            const finalEl = buildRabbitHoleMsgEl('assistant', acc, false);
            assistantEl.replaceWith(finalEl);
            state.isStreaming = false;
            renderRabbitHoleChips(finalChips);
            if (mainEl) mainEl.scrollTop = mainEl.scrollHeight;
        } catch (err) {
            const rawMsg = (err && err.message) ? String(err.message) : '';
            const isNetworkDrop = /load failed|failed to fetch|networkerror|aborted/i.test(rawMsg);
            const friendlyMsg = isNetworkDrop ? t('errors.stream_dropped') : (rawMsg || t('errors.server_down'));
            if (assistantBubble) {
                assistantBubble.innerHTML = `
                    <p style="color:#f87171; margin:0 0 0.6rem 0;">${escapeHtml(friendlyMsg)}</p>
                    <button type="button" class="btn btn--secondary btn--small rh-retry-btn">${escapeHtml(t('errors.retry_btn'))}</button>
                `;
                assistantBubble.querySelector('.rh-retry-btn')?.addEventListener('click', () => {
                    assistantEl.remove();
                    sendRabbitHoleTurn(text, mode, shownUser, true);
                });
            }
            showToast(friendlyMsg);
        } finally {
            setRabbitHoleBusy(false);
        }
    }

    async function reopenHistoryConcept(conceptId, preserveStack = false) {
        if (!preserveStack) state.focusStack = [];
        setGlobalLoading(true, 'loading.connecting');
        try {
            const res = await api('POST', `/api/topics/${conceptId}/reopen`);
            state.concept = res.concept;
            state.prompt = res.prompt;
            state.messages = res.messages || [];
            state.chips = res.chips || [];
            state.relatedConcepts = res.related_concepts || [];
            setIntroLoadingUI(Boolean(res.needs_intro));
            renderDashboard('focus');
            showView('DASHBOARD');
            if (res.needs_intro && state.concept?.id) {
                streamActiveIntro(state.concept.id);
            }
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        } finally {
            setGlobalLoading(false);
        }
    }

    // ─── Inkursja (World Collision Modal) ───
    let _incursionNextSlot = 'a';

    async function openIncursionModal() {
        const backdrop = $('#incursion-modal-backdrop');
        const graphSec = $('#incursion-graph-section');
        const chipsBox = $('#incursion-graph-chips');
        if (!backdrop) return;
        backdrop.hidden = false;
        _incursionNextSlot = 'a';

        if (graphSec && chipsBox) {
            try {
                const hist = await api('GET', '/api/history?limit=16');
                const items = hist.items || [];
                if (items.length > 0) {
                    graphSec.hidden = false;
                    chipsBox.innerHTML = '';
                    items.forEach(it => {
                        const b = document.createElement('button');
                        b.type = 'button';
                        b.className = 'incursion-node-chip';
                        b.textContent = sanitizeDashes(it.title);
                        b.addEventListener('click', () => {
                            const target = _incursionNextSlot === 'a' ? $('#input-incursion-a') : $('#input-incursion-b');
                            if (target) target.value = it.title;
                            _incursionNextSlot = _incursionNextSlot === 'a' ? 'b' : 'a';
                        });
                        chipsBox.appendChild(b);
                    });
                } else {
                    graphSec.hidden = true;
                }
            } catch (_) {
                graphSec.hidden = true;
            }
        }
    }

    async function randomizeIncursionPair() {
        try {
            const pair = await api('GET', '/api/incursion/random-pair');
            if ($('#input-incursion-a')) $('#input-incursion-a').value = pair.world_a || '';
            if ($('#input-incursion-b')) $('#input-incursion-b').value = pair.world_b || '';
        } catch (err) {
            showToast(err.message || t('errors.server_down'));
        }
    }

    // ─── Paradoks (Break Intuition Modal) ───
    async function loadParadoxPuzzle() {
        const backdrop = $('#paradox-modal-backdrop');
        const loadBox = $('#paradox-loading-state');
        const contentBox = $('#paradox-content-state');
        const revealBox = $('#paradox-reveal-box');
        const diveBtn = $('#btn-paradox-dive');
        if (!backdrop) return;

        backdrop.hidden = false;
        if (loadBox) loadBox.hidden = false;
        if (contentBox) contentBox.hidden = true;
        if (revealBox) revealBox.hidden = true;
        if (diveBtn) diveBtn.hidden = true;
        state.currentParadox = null;

        try {
            const p = await api('POST', '/api/paradox');
            state.currentParadox = p;
            if ($('#paradox-question')) $('#paradox-question').textContent = sanitizeDashes(p.question || '');
            const optsEl = $('#paradox-options');
            if (optsEl) {
                optsEl.innerHTML = '';
                (p.options || []).forEach((optText, idx) => {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = 'paradox-option';
                    btn.textContent = sanitizeDashes(optText);
                    btn.addEventListener('click', () => {
                        const allBtns = $$('#paradox-options .paradox-option');
                        allBtns.forEach((b, i) => {
                            b.disabled = true;
                            if (i === p.correct_index) b.classList.add('paradox-option--correct');
                            else if (i === idx) b.classList.add('paradox-option--wrong');
                        });
                        const verdictEl = $('#paradox-verdict');
                        if (verdictEl) {
                            verdictEl.textContent = (idx === p.correct_index) ? t('paradox.hit_label') : t('paradox.miss_label');
                        }
                        if ($('#paradox-reveal-title')) $('#paradox-reveal-title').textContent = sanitizeDashes(p.reveal_title || '');
                        if ($('#paradox-reveal-body')) $('#paradox-reveal-body').innerHTML = renderMarkdown(p.reveal_explanation || '');
                        if (revealBox) revealBox.hidden = false;
                        if (diveBtn) diveBtn.hidden = false;
                    });
                    optsEl.appendChild(btn);
                });
            }
            if (loadBox) loadBox.hidden = true;
            if (contentBox) contentBox.hidden = false;
        } catch (err) {
            backdrop.hidden = true;
            showToast(err.message || t('errors.server_down'));
        }
    }

    // ─── Sparks Inbox Modal ───
    async function loadSparksList() {
        const container = $('#sparks-inbox-list');
        if (!container) return;
        container.innerHTML = '';

        try {
            const data = await api('GET', '/api/sparks');
            const sparks = data.sparks || [];

            updateSparksNavBadge(sparks.length);

            if (sparks.length === 0) {
                container.innerHTML = `<p class="empty-state" style="color: var(--text-tertiary); font-size: var(--fs-sm); padding: var(--space-md) 0;">${t('spark_box.empty')}</p>`;
                return;
            }

            sparks.forEach(s => {
                const item = document.createElement('div');
                item.className = 'spark-item';
                item.innerHTML = `
                    <span class="spark-item__text">${escapeHtml(s.raw_text)}</span>
                    <div style="display: flex; gap: var(--space-xs);">
                        <button class="btn btn--small btn--primary btn-unpack" data-id="${s.id}" data-text="${escapeHtml(s.raw_text)}">${t('spark_box.explore_btn')}</button>
                        <button class="btn btn--small btn--ghost btn-dismiss" data-id="${s.id}">✕</button>
                    </div>
                `;
                item.querySelector('.btn-unpack').addEventListener('click', async () => {
                    $('#spark-modal-backdrop').hidden = true;
                    setGlobalLoading(true, 'loading.generating');
                    try {
                        const res = await api('POST', '/api/topics/from-thought-fast', {
                            thought: s.raw_text,
                            language: langCode
                        });
                        await api('POST', `/api/sparks/${s.id}/dismiss`).catch(() => {});
                        state.concept = res.concept;
                        state.prompt = res.prompt;
                        state.messages = res.messages || [];
                        state.chips = res.chips || [];
                        state.relatedConcepts = res.related_concepts || [];
                        state.coldStartActive = false;
                        renderDashboard('focus');
                        showView('DASHBOARD');
                        if (res.needs_intro && state.concept?.id) {
                            streamActiveIntro(state.concept.id);
                        }
                    } catch (err) {
                        showToast(err.message || t('errors.server_down'));
                    } finally {
                        setGlobalLoading(false);
                    }
                });
                item.querySelector('.btn-dismiss').addEventListener('click', async () => {
                    await api('POST', `/api/sparks/${s.id}/dismiss`).catch(() => {});
                    loadSparksList();
                });
                container.appendChild(item);
            });
        } catch (err) {
            console.error('Failed to load sparks:', err);
        }
    }

    // ─── Main Application Initialization ───
    async function init() {
        document.body.setAttribute('data-app-ready', 'true');
        // Initial instantaneous translation from bundled dictionary
        applyTranslations();
        updateGreetingAndDates();
        bindGlobalEvents();
        initDevLiveReload();

        // Register Service Worker for fast native PWA startup & static asset caching
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js').catch(() => {});
        }

        const token = localStorage.getItem('curiosity_token');
        const savedLang = localStorage.getItem('curiosity_lang') || 'pl';

        await loadLanguage(savedLang);
        await loadLanguageList();
        updateGreetingAndDates();

        if (!token) {
            showView('LANDING');
            updateTopbarAuthState();
            return;
        }

        try {
            const data = await api('GET', '/api/state');
            state.username = data.username || localStorage.getItem('curiosity_username') || 'User';
            if (data.username) localStorage.setItem('curiosity_username', data.username);
            state.batchProposals = data.batch_proposals || {};
            state.concept = (data.state === 'CONCEPT_ACTIVE') ? data.concept : null;
            state.prompt = data.prompt;
            state.messages = data.messages || [];
            state.chips = data.chips || [];
            state.relatedConcepts = data.related_concepts || [];
            state.sparksCount = data.sparks_count || 0;
            state.masteredCount = data.mastered_count || 0;
            state.ai = data.ai || {};
            state.profile = data.profile || {};
            state.coldStartActive = data.cold_start_active;

            updateTopbarAuthState(state.username);

            updateSparksNavBadge(state.sparksCount);

            if (state.coldStartActive) {
                if (!state.profile || !state.profile.onboarded) {
                    setWizardStep(0);
                    showView('ONBOARDING');
                } else {
                    await loadColdStartCards();
                    showView('COLD_START');
                }
            } else {
                if (data.state === 'CONCEPT_ACTIVE') {
                    setIntroLoadingUI(Boolean(data.needs_intro));
                    renderDashboard('focus');
                    showView('DASHBOARD');
                    if (data.needs_intro && state.concept?.id) {
                        streamActiveIntro(state.concept.id);
                    }
                } else if (Object.keys(state.batchProposals || {}).length > 0) {
                    renderDashboard('discovery');
                    showView('DASHBOARD');
                } else {
                    showView('DASHBOARD');
                    renderDashboard('discovery');
                }
            }
        } catch (err) {
            if (err.message === 'Unauthorized') {
                showView('LANDING');
            } else {
                showView('LANDING');
            }
        }
    }

    // ─── Event Bindings ───
    let eventsBound = false;
    function bindGlobalEvents() {
        if (eventsBound) return;
        eventsBound = true;

        // Topbar Auth Buttons & Landing CTA
        $('#btn-topbar-login')?.addEventListener('click', (e) => {
            e.preventDefault();
            openAuthModal('LOGIN');
        });
        $('#btn-topbar-register')?.addEventListener('click', (e) => {
            e.preventDefault();
            openAuthModal('REGISTER');
        });
        $('#btn-landing-cta')?.addEventListener('click', (e) => {
            e.preventDefault();
            const token = localStorage.getItem('curiosity_token');
            if (token || state.username) {
                if (state.coldStartActive) {
                    if (!state.profile || !state.profile.onboarded) {
                        setWizardStep(0);
                        showView('ONBOARDING');
                    } else {
                        showView('COLD_START');
                    }
                } else {
                    if (state.concept && state.concept.status === 'active') {
                        renderDashboard('focus');
                    } else {
                        renderDashboard('discovery');
                    }
                    showView('DASHBOARD');
                }
            } else {
                openAuthModal('REGISTER');
            }
        });
        $('#btn-landing-how')?.addEventListener('click', (e) => {
            e.preventDefault();
            const target = $('#landing-features');
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
        $('#btn-close-auth-modal')?.addEventListener('click', (e) => {
            e.preventDefault();
            closeAuthModal();
        });

        $('#auth-modal-backdrop')?.addEventListener('click', (e) => {
            if (e.target === $('#auth-modal-backdrop')) closeAuthModal();
        });

        $('#btn-auth-switch')?.addEventListener('click', (e) => {
            e.preventDefault();
            if (authMode === 'LOGIN') {
                authMode = 'REGISTER';
            } else {
                authMode = 'LOGIN';
            }
            updateAuthModalUI();
        });

        // User Avatar Dropdown Toggle & Actions
        const btnUserAvatar = $('#btn-user-avatar');
        const userDropdownMenu = $('#user-dropdown-menu');

        btnUserAvatar?.addEventListener('click', (e) => {
            e.stopPropagation();
            if (userDropdownMenu) {
                userDropdownMenu.hidden = !userDropdownMenu.hidden;
            }
        });

        document.addEventListener('click', (e) => {
            if (userDropdownMenu && !userDropdownMenu.hidden) {
                if (!e.target.closest('#topbar-user-profile')) {
                    userDropdownMenu.hidden = true;
                }
            }
        });

        function handleLogout() {
            if (userDropdownMenu) userDropdownMenu.hidden = true;
            localStorage.removeItem('curiosity_token');
            localStorage.removeItem('curiosity_username');
            state.username = null;
            state.concept = null;
            state.prompt = null;
            showView('LANDING');
            updateTopbarAuthState();
            showToast(t('nav.user_logout'));
        }

        $('#btn-user-menu-dashboard')?.addEventListener('click', () => {
            if (userDropdownMenu) userDropdownMenu.hidden = true;
            showView(state.coldStartActive ? (state.profile.onboarded ? 'COLD_START' : 'ONBOARDING') : 'DASHBOARD');
        });

        $('#btn-user-menu-settings')?.addEventListener('click', () => {
            if (userDropdownMenu) userDropdownMenu.hidden = true;
            populateSettingsView();
            showView('SETTINGS');
        });

        $('#btn-user-menu-logout')?.addEventListener('click', handleLogout);
        $('#btn-settings-logout')?.addEventListener('click', handleLogout);

        // Auth Form Submission
        $('#auth-form')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = $('#auth-username').value.trim();
            const password = $('#auth-password').value.trim();
            const btn = $('#btn-login-submit');
            const err = $('#auth-error');

            btn.classList.add('loading');
            err.style.display = 'none';

            try {
                let data;
                if (authMode === 'LOGIN') {
                    data = await api('POST', '/api/auth/login', { username, password });
                } else {
                    // REGISTER or FIRST_SETUP
                    data = await api('POST', '/api/auth/register', { username, password });
                }

                localStorage.setItem('curiosity_token', data.token);
                if (data.username) {
                    localStorage.setItem('curiosity_username', data.username);
                    state.username = data.username;
                }
                await api('POST', '/api/profile', { language: langCode }).catch(() => {});
                closeAuthModal();
                init();
            } catch (error) {
                err.textContent = error.message;
                err.style.display = 'block';
            } finally {
                btn.classList.remove('loading');
            }
        });

        // Dynamic Event Delegation for Chips List
        const chipsContainer = $('#onboarding-domains-chips');
        if (chipsContainer) {
            chipsContainer.addEventListener('click', (e) => {
                const chip = e.target.closest('.chip-row, .chip');
                if (chip) {
                    chip.classList.toggle('active');
                    const errBox = $('#onboarding-step1-error');
                    const activeChips = $$('#onboarding-domains-chips .chip-row.active');
                    if (errBox && activeChips.length > 0) {
                        errBox.classList.remove('visible');
                    }
                }
            });
        }

        // Adding Custom Interest Chip
        function addCustomChip() {
            const input = $('#input-custom-chip');
            if (!input) return;
            const text = input.value.trim();
            if (!text) return;

            const newChip = document.createElement('button');
            newChip.type = 'button';
            newChip.className = 'chip-row active';
            newChip.dataset.domain = text.toLowerCase().replace(/\s+/g, '_');
            newChip.innerHTML = `
                <div class="chip-row__bg" aria-hidden="true">
                    <svg class="chip-bg-icon pos-1" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                    <svg class="chip-bg-icon pos-2" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                    <svg class="chip-bg-icon pos-3" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                    <svg class="chip-bg-icon pos-4" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                </div>
                <div class="chip-row__content">
                    <svg class="chip-row__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                    </svg>
                    <span class="chip-row__label">${escapeHtml(text)}</span>
                </div>
            `;

            chipsContainer.appendChild(newChip);
            input.value = '';
            input.focus();

            const errBox = $('#onboarding-step1-error');
            if (errBox) errBox.classList.remove('visible');
        }

        const btnAddCustomChip = $('#btn-add-custom-chip');
        if (btnAddCustomChip) {
            btnAddCustomChip.addEventListener('click', addCustomChip);
        }
        const inputCustomChip = $('#input-custom-chip');
        if (inputCustomChip) {
            inputCustomChip.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    addCustomChip();
                }
            });
        }

        // Level Cards Selection (3 Equal Width Columns)
        const levelContainer = $('.level-cards-vertical');
        if (levelContainer) {
            levelContainer.addEventListener('click', (e) => {
                const card = e.target.closest('.level-card-v');
                if (!card) return;
                $$('.level-card-v').forEach(c => c.classList.remove('active'));
                card.classList.add('active');
                selectedLevel = card.dataset.level || 'builder';
            });
        }

        // Onboarding Step 0: Language & Form of Address
        $$('#onboarding-lang-pills .lang-pill').forEach(btn => {
            btn.addEventListener('click', async () => {
                $$('#onboarding-lang-pills .lang-pill').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                const code = btn.dataset.lang;
                await switchLanguage(code);
            });
        });

        $$('#onboarding-gender-grid .gender-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                $$('#onboarding-gender-grid .gender-pill').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                selectedGender = btn.dataset.gender || 'neutral';
                const customWrap = $('#step0-custom-gender-wrap');
                if (selectedGender === 'custom') {
                    if (customWrap) customWrap.style.display = 'block';
                    $('#input-custom-gender')?.focus();
                } else {
                    if (customWrap) customWrap.style.display = 'none';
                }
            });
        });

        // Wizard Step Navigation
        $('#btn-wizard-step0-next')?.addEventListener('click', () => setWizardStep(1));
        $('#btn-wizard-step1-prev')?.addEventListener('click', () => setWizardStep(0));

        const btnStep1Next = $('#btn-wizard-step1-next');
        if (btnStep1Next) {
            btnStep1Next.addEventListener('click', () => {
                const selectedChips = $$('#onboarding-domains-chips .chip-row.active');
                const errBox = $('#onboarding-step1-error');
                const chipsEl = $('#onboarding-domains-chips');

                if (selectedChips.length === 0) {
                    if (errBox) errBox.classList.add('visible');
                    return;
                }

                if (errBox) errBox.classList.remove('visible');
                setWizardStep(2);
            });
        }

        const btnStep2Prev = $('#btn-wizard-step2-prev');
        if (btnStep2Prev) {
            btnStep2Prev.addEventListener('click', () => setWizardStep(1));
        }
        const btnStep2Next = $('#btn-wizard-step2-next');
        if (btnStep2Next) {
            btnStep2Next.addEventListener('click', () => setWizardStep(3));
        }

        const btnStep3Prev = $('#btn-wizard-step3-prev');
        if (btnStep3Prev) {
            btnStep3Prev.addEventListener('click', () => setWizardStep(2));
        }

        // Wizard Submit Button (Final Step)
        const btnOnboardingSubmit = $('#btn-onboarding-submit');
        if (btnOnboardingSubmit) {
            btnOnboardingSubmit.addEventListener('click', async (e) => {
                e.preventDefault();
                const activeChips = Array.from($$('#onboarding-domains-chips .chip-row.active')).map(c => (c.querySelector('.chip-row__label')?.textContent || c.textContent).trim().replace(/^✨\s*/, ''));
                const recentThought = ($('#onboarding-recent-input')?.value || '').trim();
                const formOfAddress = selectedGender === 'custom'
                    ? ($('#input-custom-gender')?.value.trim() || 'neutral')
                    : selectedGender;

                setGlobalLoading(true, 'loading.onboarding');
                try {
                    const res = await api('POST', '/api/onboarding', {
                        interests: activeChips.length > 0 ? activeChips : ['Matematyka', 'Computer Science'],
                        level: selectedLevel,
                        recent_thought: recentThought,
                        language: langCode,
                        form_of_address: formOfAddress
                    });

                    state.coldStartCards = res.cards || [];
                    state.profile = res.profile || {};
                    renderColdStartCards();
                    showView('COLD_START');
                } catch (err) {
                    showToast(err.message || t('errors.server_down'));
                } finally {
                    setGlobalLoading(false);
                }
            });
        }

        // Local Loader for Cold Start Cards
        function setColdStartCardsLoading(isLoading) {
            const loader = $('#cold-start-cards-loader');
            const rerollBtn = $('#btn-cold-start-reroll');
            const submitBtn = $('#btn-submit-cold-start-thought');
            if (loader) loader.hidden = !isLoading;
            if (rerollBtn) {
                rerollBtn.disabled = isLoading;
                rerollBtn.style.opacity = isLoading ? '0.5' : '1';
                rerollBtn.style.pointerEvents = isLoading ? 'none' : 'auto';
            }
            if (submitBtn) {
                submitBtn.disabled = isLoading;
            }
        }

        // Cold Start Reroll Action (Local Cards Spinner)
        const btnColdStartReroll = $('#btn-cold-start-reroll');
        if (btnColdStartReroll) {
            btnColdStartReroll.addEventListener('click', async () => {
                const rejected = (state.coldStartCards || []).map(c => c.title);
                setColdStartCardsLoading(true);
                try {
                    const res = await api('POST', '/api/cold-start/regenerate', {
                        rejected_topics: rejected,
                        language: langCode
                    });
                    state.coldStartCards = res.cards || [];
                    renderColdStartCards();
                } catch (err) {
                    showToast(err.message || t('errors.server_down'));
                } finally {
                    setColdStartCardsLoading(false);
                }
            });
        }

        // Submit Custom Thought in Unified Cold Start (Directly Activates Concept & Enters Dashboard)
        const formColdStartThought = $('#form-cold-start-thought');
        const inputThought = $('#input-cold-start-thought');
        if (formColdStartThought) {
            formColdStartThought.addEventListener('submit', async (e) => {
                e.preventDefault();
                const thought = (inputThought?.value || '').trim();
                if (!thought) return;

                setGlobalLoading(true, 'loading.generating');
                try {
                    const res = await api('POST', '/api/topics/from-thought', {
                        thought: thought,
                        language: langCode
                    });

                    state.concept = res.concept;
                    state.prompt = res.prompt;
                    state.messages = res.messages || [];
                    state.chips = res.chips || [];
                    state.relatedConcepts = res.related_concepts || [];
                    state.coldStartActive = false;
                    renderDashboard('focus');
                    showView('DASHBOARD');
                    if (inputThought) inputThought.value = '';
                } catch (err) {
                    showToast(err.message || t('errors.server_down'));
                } finally {
                    setGlobalLoading(false);
                }
            });
        }

        // Brand Click ALWAYS navigates back to Landing Page
        $('#nav-brand')?.addEventListener('click', (e) => {
            e.preventDefault();
            showView('LANDING');
        });

        // Topbar & Mobile Bottom Nav Buttons
        $('#btn-nav-sparks')?.addEventListener('click', () => {
            loadSparksList();
            $('#spark-modal-backdrop').hidden = false;
        });
        $('#btn-nav-constellation')?.addEventListener('click', () => {
            showView('CONSTELLATION');
            renderConstellation();
        });
        $('#btn-nav-history')?.addEventListener('click', () => {
            showView('HISTORY');
            loadHistoryArchive();
        });
        $('#btn-nav-settings')?.addEventListener('click', () => {
            populateSettingsView();
            showView('SETTINGS');
        });
        $('#btn-mobile-nav-dashboard')?.addEventListener('click', () => {
            if (state.concept && state.concept.status === 'active') {
                leaveActiveFocus(true);
            } else {
                showView('DASHBOARD');
                renderDashboard('discovery');
            }
        });
        $('#btn-mobile-nav-sparks')?.addEventListener('click', () => {
            loadSparksList();
            $('#spark-modal-backdrop').hidden = false;
        });
        $('#btn-mobile-nav-constellation')?.addEventListener('click', () => {
            showView('CONSTELLATION');
            renderConstellation();
        });
        $('#btn-mobile-nav-history')?.addEventListener('click', () => {
            showView('HISTORY');
            loadHistoryArchive();
        });

        $('#select-settings-address')?.addEventListener('change', async (e) => {
            const formVal = e.target.value;
            if (state.profile) state.profile.form_of_address = formVal;
            if (localStorage.getItem('curiosity_token')) {
                await api('POST', '/api/profile', { form_of_address: formVal }).catch(() => {});
            }
        });

        $('#select-settings-level')?.addEventListener('change', async (e) => {
            const levelVal = e.target.value;
            if (state.profile) state.profile.grounding_level = levelVal;
            if (localStorage.getItem('curiosity_token')) {
                await api('POST', '/api/profile', { grounding_level: levelVal }).catch(() => {});
            }
        });

        $('#btn-constellation-back')?.addEventListener('click', () => showView('DASHBOARD'));
        $('#btn-history-back')?.addEventListener('click', () => showView('DASHBOARD'));
        $('#btn-settings-back')?.addEventListener('click', () => showView('DASHBOARD'));

        // History Filter Pills (All / Saved)
        $$('#history-filter-pills .history-filter-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                $$('#history-filter-pills .history-filter-pill').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                state.historyFilter = btn.dataset.filter || 'all';
                renderHistoryList();
            });
        });

        // Daily Feed: Spotlight "O czym myślisz?" instant streaming search
        $('#feed-spotlight-form')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const input = $('#feed-spotlight-input');
            const thought = (input?.value || '').trim();
            if (!thought) return;

            const btn = $('#btn-feed-spotlight-submit');
            if (btn) btn.disabled = true;
            setGlobalLoading(true, 'loading.generating');
            try {
                const res = await api('POST', '/api/topics/from-thought-fast', {
                    thought,
                    language: langCode
                });
                state.concept = res.concept;
                state.prompt = res.prompt;
                state.messages = res.messages || [];
                state.chips = res.chips || [];
                state.relatedConcepts = res.related_concepts || [];
                state.coldStartActive = false;
                if (input) input.value = '';
                setIntroLoadingUI(Boolean(res.needs_intro));
                renderDashboard('focus');
                showView('DASHBOARD');
                if (res.needs_intro && state.concept?.id) {
                    streamActiveIntro(state.concept.id);
                }
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.disabled = false;
                setGlobalLoading(false);
            }
        });

        // Daily Feed: Inline Paradox Card Actions
        $('#btn-feed-paradox-next')?.addEventListener('click', () => loadDailyParadox(true));
        $('#btn-feed-paradox-dive')?.addEventListener('click', async () => {
            if (!state.dailyParadox) return;
            const btn = $('#btn-feed-paradox-dive');
            if (btn) btn.classList.add('loading');
            try {
                const res = await api('POST', '/api/paradox/adopt', state.dailyParadox);
                state.concept = res.concept;
                state.prompt = res.prompt;
                state.messages = res.messages || [];
                state.chips = res.chips || [];
                state.relatedConcepts = res.related_concepts || [];
                state.coldStartActive = false;
                renderDashboard('focus');
                showView('DASHBOARD');
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.classList.remove('loading');
            }
        });

        // Daily Feed: Inline World Incursion Card Actions
        $('#btn-feed-incursion-random')?.addEventListener('click', async () => {
            try {
                const pair = await api('GET', '/api/incursion/random-pair');
                if ($('#input-feed-incursion-a')) $('#input-feed-incursion-a').value = sanitizeDashes(pair.world_a || '');
                if ($('#input-feed-incursion-b')) $('#input-feed-incursion-b').value = sanitizeDashes(pair.world_b || '');
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            }
        });

        $('#feed-incursion-form')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const wa = ($('#input-feed-incursion-a')?.value || '').trim();
            const wb = ($('#input-feed-incursion-b')?.value || '').trim();
            if (!wa || !wb) return;
            const btn = $('#btn-feed-incursion-submit');
            if (btn) btn.classList.add('loading');
            setGlobalLoading(true, 'incursion.loading');
            try {
                const res = await api('POST', '/api/incursion', { world_a: wa, world_b: wb });
                state.concept = res.concept;
                state.prompt = res.prompt;
                state.messages = res.messages || [];
                state.chips = res.chips || [];
                state.relatedConcepts = res.related_concepts || [];
                state.coldStartActive = false;
                renderDashboard('focus');
                showView('DASHBOARD');
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.classList.remove('loading');
                setGlobalLoading(false);
            }
        });

        // Effortless Zero-Lock-In Back from Focus Reader + Branch Return + Inline [[Concept]] Clicks
        $('#btn-focus-context-mobile')?.addEventListener('click', openFocusContextModal);
        $('#btn-focus-context-desktop')?.addEventListener('click', openFocusContextModal);
        $('#btn-close-focus-context-modal')?.addEventListener('click', closeFocusContextModal);
        $('#focus-context-modal-backdrop')?.addEventListener('click', (e) => {
            if (e.target.id === 'focus-context-modal-backdrop') closeFocusContextModal();
        });

        $('#btn-mobile-focus-abandon')?.addEventListener('click', () => leaveActiveFocus(false));
        $('#btn-focus-back-desktop')?.addEventListener('click', () => leaveActiveFocus(false));
        $('#btn-focus-branch-return')?.addEventListener('click', () => leaveActiveFocus(false));
        $('#btn-mobile-focus-bookmark')?.addEventListener('click', () => toggleFocusBookmark());
        $('#btn-focus-bookmark-desktop')?.addEventListener('click', () => toggleFocusBookmark());
        $('#btn-focus-like')?.addEventListener('click', () => setFocusTaste(1));
        $('#btn-focus-dislike')?.addEventListener('click', () => setFocusTaste(-1));

        // Event delegation for clickable inline [[Concept]] links anywhere inside Focus
        $('#dashboard-stage-focus')?.addEventListener('click', (e) => {
            const linkBtn = e.target.closest('.inline-concept-link');
            if (!linkBtn) return;
            e.preventDefault();
            const targetTitle = linkBtn.dataset.conceptTarget || linkBtn.textContent.trim();
            const parentEl = linkBtn.closest('p, li, blockquote');
            const parentText = extractCleanContextSnippet(parentEl, linkBtn.textContent.trim());
            openBranchedConcept(targetTitle, parentText);
        });

        $('#btn-discovery-save-spark')?.addEventListener('click', async () => {
            if (!state.concept) return;
            try {
                await api('POST', '/api/topics/save-to-sparks', {
                    title: state.concept.title,
                    domain: state.concept.domain || 'General',
                    summary: state.concept.summary || '',
                    concept_id: state.concept.id
                });
                state.sparksCount = (state.sparksCount || 0) + 1;
                updateSparksNavBadge(state.sparksCount);
                showToast(t('focus_card.saved_to_sparks_toast'));
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            }
        });

        $('#btn-dashboard-reroll-batch')?.addEventListener('click', async () => {
            await loadBatchSuggestions(true);
        });

        $$('#dashboard-vector-pills .vector-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                const vector = btn.dataset.vector;
                if (!vector || vector === state.activeVector) return;
                state.activeVector = vector;
                renderDashboard('discovery');
            });
        });

        // Dashboard Stage 2: Focus Actions & Robust Clipboard Copy
        $('#btn-focus-abandon')?.addEventListener('click', async (e) => {
            e.preventDefault();
            if (!state.concept) return;
            const conceptId = state.concept.id;
            const btn = $('#btn-focus-abandon');
            if (btn) btn.classList.add('loading');
            try {
                await api('POST', `/api/topics/${conceptId}/abandon`);
                showToast(t('focus_card.abandon_toast'));
                state.concept = null;
                state.prompt = null;
                state.batchProposals = null;
                await loadBatchSuggestions(false);
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.classList.remove('loading');
            }
        });

        async function copyPromptToClipboard() {
            const text = $('#prompt-card-content')?.textContent || '';
            if (!text) return false;
            try {
                if (navigator.clipboard && window.isSecureContext) {
                    await navigator.clipboard.writeText(text);
                } else {
                    const ta = document.createElement('textarea');
                    ta.value = text;
                    ta.style.position = 'fixed';
                    ta.style.opacity = '0';
                    document.body.appendChild(ta);
                    ta.focus();
                    ta.select();
                    document.execCommand('copy');
                    document.body.removeChild(ta);
                }
                const toast = $('#copy-feedback-toast');
                if (toast) {
                    toast.style.display = 'inline-block';
                    setTimeout(() => { toast.style.display = 'none'; }, 2200);
                }
                return true;
            } catch (err) {
                showToast(t('errors.copy_failed'));
                return false;
            }
        }

        $('#btn-copy-prompt')?.addEventListener('click', copyPromptToClipboard);

        $('#btn-launch-chatgpt')?.addEventListener('click', async () => {
            const text = $('#prompt-card-content')?.textContent || '';
            await copyPromptToClipboard();
            const url = text ? `https://chatgpt.com/?q=${encodeURIComponent(text)}` : 'https://chatgpt.com/';
            window.open(url, '_blank', 'noopener,noreferrer');
        });

        $('#btn-launch-claude')?.addEventListener('click', async () => {
            const text = $('#prompt-card-content')?.textContent || '';
            await copyPromptToClipboard();
            const url = text ? `https://claude.ai/new?q=${encodeURIComponent(text)}` : 'https://claude.ai/';
            window.open(url, '_blank', 'noopener,noreferrer');
        });

        $('#btn-launch-gemini')?.addEventListener('click', async () => {
            const text = $('#prompt-card-content')?.textContent || '';
            await copyPromptToClipboard();
            window.open('https://gemini.google.com/app', '_blank', 'noopener,noreferrer');
        });

        $('#btn-focus-finish')?.addEventListener('click', () => {
            if (!state.concept) return;
            const subtitle = $('#complete-modal-subtitle');
            if (subtitle) {
                subtitle.textContent = t('complete_modal.subtitle', { topic: state.concept.title });
            }
            const optDetails = $('#complete-modal-backdrop .sheet-optional-details');
            if (optDetails) optDetails.open = false;
            $('#complete-modal-backdrop').hidden = false;
        });

        // Tap outside backdrop to dismiss any native bottom sheet / modal
        ['#spark-modal-backdrop', '#complete-modal-backdrop', '#incursion-modal-backdrop', '#paradox-modal-backdrop'].forEach(sel => {
            const backdrop = $(sel);
            backdrop?.addEventListener('click', (e) => {
                if (e.target === backdrop) backdrop.hidden = true;
            });
        });

        // Complete Session Modal Trigger
        $('#btn-concept-finish')?.addEventListener('click', () => {
            if (!state.concept) return;
            const subtitle = $('#complete-modal-subtitle');
            if (subtitle) {
                subtitle.textContent = t('complete_modal.subtitle', { topic: state.concept.title });
            }
            $('#complete-modal-backdrop').hidden = false;
        });

        $('#btn-close-complete-modal')?.addEventListener('click', () => {
            $('#complete-modal-backdrop').hidden = true;
        });
        $('#btn-cancel-complete')?.addEventListener('click', () => {
            $('#complete-modal-backdrop').hidden = true;
        });

        $('#complete-session-form')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!state.concept) return;
            const conceptId = state.concept.id;
            const coexplored = $('#input-coexplored').value.trim();
            const notes = $('#input-notes').value.trim();
            const btn = $('#btn-confirm-complete');

            btn.classList.add('loading');
            try {
                const res = await api('POST', `/api/topics/${conceptId}/complete`, {
                    co_explored_text: coexplored,
                    notes: notes
                });
                $('#complete-modal-backdrop').hidden = true;
                $('#input-coexplored').value = '';
                $('#input-notes').value = '';
                state.concept = null;
                state.prompt = null;
                state.messages = [];
                state.chips = [];
                state.coldStartActive = false;
                showToast(t('complete_modal.saved_toast') || t('complete_modal.title'));

                const freshProposals = res.proposals || {};
                if (Object.keys(freshProposals).length > 0) {
                    state.batchProposals = freshProposals;
                    state.concept = freshProposals[state.activeVector] || Object.values(freshProposals)[0];
                    renderDashboard('discovery');
                    showView('DASHBOARD');
                } else {
                    showView('DASHBOARD');
                    const stageDiscovery = $('#dashboard-stage-discovery');
                    const stageFocus = $('#dashboard-stage-focus');
                    if (stageDiscovery) stageDiscovery.hidden = false;
                    if (stageFocus) stageFocus.hidden = true;
                    document.body.removeAttribute('data-focus-active');
                    await loadBatchSuggestions(false);
                }
            } catch (err) {
                showToast(err.message);
            } finally {
                btn.classList.remove('loading');
            }
        });

        // Built-in Rabbit-Hole Composer & Lenses
        $('#rabbit-hole-form')?.addEventListener('submit', (e) => {
            e.preventDefault();
            const val = ($('#rabbit-hole-input')?.value || '').trim();
            if (val) sendRabbitHoleTurn(val, 'free');
        });

        $$('#rabbit-hole-lenses .rh-lens-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                const lens = btn.dataset.lens;
                if (lens && !state.isStreaming) {
                    sendRabbitHoleTurn('', lens, btn.textContent.trim());
                }
            });
        });

        // Inkursja Modal Events
        $('#btn-open-incursion')?.addEventListener('click', openIncursionModal);
        $('#btn-close-incursion-modal')?.addEventListener('click', () => {
            $('#incursion-modal-backdrop').hidden = true;
        });
        $('#btn-incursion-random')?.addEventListener('click', randomizeIncursionPair);
        $('#incursion-form')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            const wa = ($('#input-incursion-a')?.value || '').trim();
            const wb = ($('#input-incursion-b')?.value || '').trim();
            if (!wa || !wb) return;
            const btn = $('#btn-incursion-submit');
            if (btn) btn.classList.add('loading');
            setGlobalLoading(true, 'incursion.loading');
            try {
                const res = await api('POST', '/api/incursion', { world_a: wa, world_b: wb });
                $('#incursion-modal-backdrop').hidden = true;
                state.concept = res.concept;
                state.prompt = res.prompt;
                state.messages = res.messages || [];
                state.chips = res.chips || [];
                state.relatedConcepts = res.related_concepts || [];
                state.coldStartActive = false;
                renderDashboard('focus');
                showView('DASHBOARD');
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.classList.remove('loading');
                setGlobalLoading(false);
            }
        });

        // Paradoks Modal Events
        $('#btn-open-paradox')?.addEventListener('click', loadParadoxPuzzle);
        $('#btn-close-paradox-modal')?.addEventListener('click', () => {
            $('#paradox-modal-backdrop').hidden = true;
        });
        $('#btn-paradox-next')?.addEventListener('click', loadParadoxPuzzle);
        $('#btn-paradox-dive')?.addEventListener('click', async () => {
            if (!state.currentParadox) return;
            const btn = $('#btn-paradox-dive');
            if (btn) btn.classList.add('loading');
            try {
                const res = await api('POST', '/api/paradox/adopt', state.currentParadox);
                $('#paradox-modal-backdrop').hidden = true;
                state.concept = res.concept;
                state.prompt = res.prompt;
                state.messages = res.messages || [];
                state.chips = res.chips || [];
                state.relatedConcepts = res.related_concepts || [];
                state.coldStartActive = false;
                renderDashboard('focus');
                showView('DASHBOARD');
            } catch (err) {
                showToast(err.message || t('errors.server_down'));
            } finally {
                if (btn) btn.classList.remove('loading');
            }
        });

        // Spark Inbox Floating Button & Modal
        $('#btn-floating-spark')?.addEventListener('click', () => {
            loadSparksList();
            $('#spark-modal-backdrop').hidden = false;
            $('#input-spark-text').focus();
        });
        $('#btn-close-spark-modal')?.addEventListener('click', () => {
            $('#spark-modal-backdrop').hidden = true;
        });

        $('#btn-submit-spark')?.addEventListener('click', submitSpark);
        $('#input-spark-text')?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') submitSpark();
        });

        // Keyboard Shortcut: Space on Dashboard
        document.addEventListener('keydown', (e) => {
            if (e.code === 'Space' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName) && state.view === 'DASHBOARD') {
                e.preventDefault();
                loadSparksList();
                $('#spark-modal-backdrop').hidden = false;
                setTimeout(() => $('#input-spark-text')?.focus(), 50);
            }
            if (e.key === 'Escape') {
                $('#spark-modal-backdrop').hidden = true;
                $('#complete-modal-backdrop').hidden = true;
                if ($('#incursion-modal-backdrop')) $('#incursion-modal-backdrop').hidden = true;
                if ($('#paradox-modal-backdrop')) $('#paradox-modal-backdrop').hidden = true;
                closeAuthModal();
            }
        });

    }

    async function submitSpark() {
        const input = $('#input-spark-text');
        const text = input.value.trim();
        if (!text) return;

        try {
            await api('POST', '/api/sparks', {
                text: text,
                parent_concept_id: state.concept ? state.concept.id : null
            });
            input.value = '';
            showToast(t('spark_box.title'));
            loadSparksList();
        } catch (err) {
            showToast(err.message);
        }
    }

    function escapeHtml(str) {
        if (!str) return '';
        const p = document.createElement('p');
        p.textContent = sanitizeDashes(String(str));
        return p.innerHTML;
    }

    // ─── Instant Dev Hot-Reload & CSS Hot-Swap (Localhost dev only - never wastes iOS 5G SSE slots!) ───
    function initDevLiveReload() {
        if (!window.EventSource) return;
        const host = window.location.hostname;
        if (host !== 'localhost' && host !== '127.0.0.1') return;
        let es = null;
        let retryTimeout = null;

        function connect() {
            try {
                es = new EventSource('/api/dev/live-reload');
                es.addEventListener('change', (e) => {
                    try {
                        const data = JSON.parse(e.data);
                        if (data.type === 'css') {
                            // Instant CSS hot-swap without page reload or loss of state
                            const links = document.querySelectorAll('link[rel="stylesheet"]');
                            links.forEach(link => {
                                const url = new URL(link.href, window.location.origin);
                                url.searchParams.set('_hot', Date.now());
                                link.href = url.toString();
                            });
                        } else {
                            // Full page reload for JS/HTML/JSON changes
                            window.location.reload();
                        }
                    } catch (err) {
                        window.location.reload();
                    }
                });

                es.onerror = () => {
                    es.close();
                    clearTimeout(retryTimeout);
                    retryTimeout = setTimeout(connect, 2000);
                };
            } catch (err) {
                // Ignore in offline / production modes
            }
        }

        connect();
    }

    // Start App immediately or upon DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
