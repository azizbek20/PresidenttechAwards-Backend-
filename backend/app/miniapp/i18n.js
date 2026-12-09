// UI copy in uz / ru / en. API `detail` texts are Uzbek and shown as is.
const STR = {
  uz: {
    app_title: "EYE DETECT",
    loading: "Yuklanmoqda…",
    reopen: "Mini-ilovani yopib, qayta oching",
    generic_error: "Xatolik yuz berdi",
    retry: "Qayta urinish",
    back: "Orqaga",
    history: "Tarix",
    history_empty: "Hali tahlil yo'q",
    choose_type: "Tahlil turini tanlang",
    no_types: "Hozircha tahlil mavjud emas",
    shoot: "Suratga olish",
    flip: "Kamerani almashtirish",
    sending: "Tahlil qilinmoqda…",
    pick_photo: "Rasm tanlash",
    cam_title: "Kameraga ruxsat",
    cam_text: "Suratga olish uchun kamera kerak. Rasm faqat tahlil uchun yuboriladi.",
    allow: "Ruxsat berish",
    not_now: "Hozir emas",
    body_site_label: "Tana qismi",
    body_site_placeholder: "Masalan: chap bilak",
    risk_low: "Past xavf",
    risk_medium: "O'rtacha xavf",
    risk_high: "Yuqori xavf",
    risk_ungradable: "Baholab bo'lmadi",
    demo_badge: "Demo natija",
    recommendation: "Tavsiya",
    findings: "Topilmalar",
    again: "Yana tekshirish",
  },
  ru: {
    app_title: "EYE DETECT",
    loading: "Загрузка…",
    reopen: "Закройте мини-приложение и откройте его снова",
    generic_error: "Произошла ошибка",
    retry: "Повторить",
    back: "Назад",
    history: "История",
    history_empty: "Анализов пока нет",
    choose_type: "Выберите тип анализа",
    no_types: "Анализы пока недоступны",
    shoot: "Сделать снимок",
    flip: "Сменить камеру",
    sending: "Идёт анализ…",
    pick_photo: "Выбрать фото",
    cam_title: "Доступ к камере",
    cam_text: "Камера нужна для снимка. Фото отправляется только для анализа.",
    allow: "Разрешить",
    not_now: "Не сейчас",
    body_site_label: "Часть тела",
    body_site_placeholder: "Например: левое предплечье",
    risk_low: "Низкий риск",
    risk_medium: "Средний риск",
    risk_high: "Высокий риск",
    risk_ungradable: "Не удалось оценить",
    demo_badge: "Демо-результат",
    recommendation: "Рекомендация",
    findings: "Находки",
    again: "Проверить ещё",
  },
  en: {
    app_title: "EYE DETECT",
    loading: "Loading…",
    reopen: "Close the mini app and open it again",
    generic_error: "Something went wrong",
    retry: "Try again",
    back: "Back",
    history: "History",
    history_empty: "No analyses yet",
    choose_type: "Choose an analysis",
    no_types: "No analysis is available yet",
    shoot: "Take photo",
    flip: "Switch camera",
    sending: "Analysing…",
    pick_photo: "Choose photo",
    cam_title: "Camera access",
    cam_text: "The camera is needed to take the photo. It is sent only for the analysis.",
    allow: "Allow",
    not_now: "Not now",
    body_site_label: "Body site",
    body_site_placeholder: "E.g. left forearm",
    risk_low: "Low risk",
    risk_medium: "Medium risk",
    risk_high: "High risk",
    risk_ungradable: "Could not grade",
    demo_badge: "Demo result",
    recommendation: "Recommendation",
    findings: "Findings",
    again: "Check again",
  },
};

const LOCALES = { uz: "uz-UZ", ru: "ru-RU", en: "en-GB" };

function normalise(code) {
  const c = String(code || "").slice(0, 2).toLowerCase();
  return c in STR ? c : "uz";
}

function stored() {
  try {
    return localStorage.getItem("eye.lang");
  } catch {
    return null; // some WebViews disable storage
  }
}

let current = normalise(stored());

export function t(key) {
  return STR[current][key] ?? STR.uz[key] ?? key;
}

export function locale() {
  return LOCALES[current];
}

export function apply(root = document) {
  document.documentElement.lang = current;
  for (const el of root.querySelectorAll("[data-i18n]")) el.textContent = t(el.dataset.i18n);
  for (const el of root.querySelectorAll("[data-i18n-placeholder]")) {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  }
  for (const el of root.querySelectorAll("[data-i18n-label]")) {
    el.setAttribute("aria-label", t(el.dataset.i18nLabel));
  }
}

export function setLang(code) {
  current = normalise(code);
  try {
    localStorage.setItem("eye.lang", current);
  } catch {
    // keep the language for this page load only
  }
  apply();
}
