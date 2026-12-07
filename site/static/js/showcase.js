(function () {
  "use strict";

  var dataEl = document.getElementById("showcase-data");
  if (!dataEl) return;

  var data;
  try {
    data = JSON.parse(dataEl.textContent);
    if (typeof data === "string") data = JSON.parse(data);
  } catch (err) { return; }

  var lang = (document.documentElement.lang || "en").toLowerCase().indexOf("ru") === 0 ? "ru" : "en";
  var frame = document.getElementById("showcase-frame");
  var stage = document.querySelector(".showcase-stage");
  var empty = document.getElementById("showcase-empty");
  var meta = document.getElementById("showcase-meta");
  var promptButtons = Array.prototype.slice.call(document.querySelectorAll("[data-prompt]"));
  var modelButtons = Array.prototype.slice.call(document.querySelectorAll("[data-model]"));

  var promptId = data.prompts.length ? data.prompts[0].id : "";
  var modelId = data.models.length ? data.models[0].id : "";

  function findPrompt(id) {
    for (var i = 0; i < data.prompts.length; i++) if (data.prompts[i].id === id) return data.prompts[i];
    return null;
  }
  function findModel(id) {
    for (var i = 0; i < data.models.length; i++) if (data.models[i].id === id) return data.models[i];
    return null;
  }
  function promptLabel(p) { return lang === "ru" ? p.label_ru : p.label_en; }
  function promptTag(p) { return lang === "ru" ? p.tag_ru : p.tag_en; }

  function resultFor(model, prompt) {
    if (!model || !model.results) return "";
    return model.results[prompt.id] || "";
  }

  function setPressed(buttons, attr, activeId) {
    buttons.forEach(function (button) {
      var active = button.getAttribute(attr) === activeId;
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function render() {
    var prompt = findPrompt(promptId);
    var model = findModel(modelId);
    if (!prompt || !model) return;

    setPressed(promptButtons, "data-prompt", promptId);
    setPressed(modelButtons, "data-model", modelId);

    if (prompt.aspect) {
      var h = Math.max(260, Math.round(stage.clientWidth * prompt.aspect));
      stage.style.height = h + "px";
      frame.style.height = h + "px";
    } else {
      stage.style.height = "";
      frame.style.height = "";
    }

    var src = resultFor(model, prompt);
    if (src) {
      if (frame.getAttribute("data-src") !== src) {
        frame.setAttribute("data-src", src);
        frame.src = src;
      }
      frame.hidden = false;
      empty.hidden = true;
    } else {
      frame.hidden = true;
      frame.removeAttribute("src");
      frame.removeAttribute("data-src");
      empty.hidden = false;
      var line = empty.querySelector("p");
      if (line) line.textContent = line.getAttribute("data-empty-" + lang) || line.getAttribute("data-empty-en");
    }

    meta.textContent = model.label + " · " + model.detail + " — " + prompt.code + " " + promptLabel(prompt);
    meta.setAttribute("title", promptTag(prompt));
  }

  promptButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      promptId = button.getAttribute("data-prompt");
      render();
    });
  });
  modelButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      modelId = button.getAttribute("data-model");
      render();
    });
  });

  var params = new URLSearchParams(window.location.search);
  var requestedPrompt = params.get("prompt");
  var requestedModel = params.get("model");
  if (requestedPrompt && findPrompt(requestedPrompt)) promptId = requestedPrompt;
  if (requestedModel && findModel(requestedModel)) modelId = requestedModel;

  window.addEventListener("resize", function () {
    var prompt = findPrompt(promptId);
    if (prompt && prompt.aspect) {
      var h = Math.max(260, Math.round(stage.clientWidth * prompt.aspect));
      stage.style.height = h + "px";
      frame.style.height = h + "px";
    }
  });

  render();
})();
