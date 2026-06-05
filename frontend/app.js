const SESSION_KEY = "smartlamps_session_id";

const chatEl = document.getElementById("chat");
const formEl = document.getElementById("form");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send-btn");
const typingEl = document.getElementById("typing");

let sessionId = localStorage.getItem(SESSION_KEY) || null;
let busy = false;

function setBusy(value) {
  busy = value;
  sendBtn.disabled = value;
  inputEl.disabled = value;
  typingEl.hidden = !value;
}

function appendMessage(role, text, products = []) {
  const wrap = document.createElement("div");
  wrap.className = `message ${role}`;

  const textNode = document.createElement("div");
  textNode.textContent = text;
  wrap.appendChild(textNode);

  if (products.length > 0) {
    const productsEl = document.createElement("div");
    productsEl.className = "products";

    products.forEach((p) => {
      const card = document.createElement("div");
      card.className = "product-card";

      if (p.image_urls && p.image_urls.length > 0) {
        const img = document.createElement("img");
        img.src = p.image_urls[0];
        img.alt = p.name;
        img.loading = "lazy";
        card.appendChild(img);
      }

      const info = document.createElement("div");
      info.className = "product-info";

      const title = document.createElement("h3");
      title.textContent = p.name;
      info.appendChild(title);

      const meta = document.createElement("div");
      meta.className = "product-meta";
      const stockText = p.in_stock
        ? `В наличии: ${p.quantity_total} шт.`
        : "Нет в наличии";
      const stockClass = p.in_stock ? "" : " out-of-stock";

      meta.innerHTML = `
        <div class="price">${formatPrice(p.price_rub)}</div>
        <div class="${stockClass.trim()}">${stockText}</div>
        <div>${p.power_w} Вт · ${p.lumens} лм · ${p.series}</div>
      `;
      info.appendChild(meta);
      card.appendChild(info);
      productsEl.appendChild(card);
    });

    wrap.appendChild(productsEl);
  }

  chatEl.appendChild(wrap);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function formatPrice(value) {
  if (value == null) return "Цена не указана";
  return `${Number(value).toLocaleString("ru-RU")} ₽`;
}

async function apiPost(url, body) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Ошибка сервера");
  }
  return data;
}

async function startChat() {
  setBusy(true);
  try {
    const data = await apiPost("/api/chat/start", { session_id: sessionId });
    sessionId = data.session_id;
    localStorage.setItem(SESSION_KEY, sessionId);
    appendMessage("bot", data.reply, data.products || []);
  } catch (err) {
    appendMessage("error", `Не удалось начать чат: ${err.message}`);
  } finally {
    setBusy(false);
    inputEl.focus();
  }
}

async function sendMessage(text) {
  setBusy(true);
  appendMessage("user", text);

  try {
    const data = await apiPost("/api/chat", {
      session_id: sessionId,
      message: text,
    });
    sessionId = data.session_id;
    localStorage.setItem(SESSION_KEY, sessionId);
    appendMessage("bot", data.reply, data.products || []);
  } catch (err) {
    appendMessage("error", err.message);
  } finally {
    setBusy(false);
    inputEl.focus();
  }
}

formEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = inputEl.value.trim();
  if (!text || busy) return;
  inputEl.value = "";
  await sendMessage(text);
});

startChat();
