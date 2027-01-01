export function mount(root, { ui, send, language, asset }) {
  const ru = language === "ru",
    t = (a, b) => (ru ? a : b);
  const el = ui.element,
    timer = ui.timer();
  let draft = "",
    lastPhase,
    previous;
  const box = el("section", "", "studio");
  const cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  const header = el("header");
  header.append(
    cover,
    el("strong", t("Колесо фортуны", "Lucky Wheel")),
    timer.node,
  );
  const area = el("div", "", "play");
  box.append(header, area);
  root.replaceChildren(box);
  return {
    update({
      state: s,
      personal,
      participants: people,
      playerId: id,
      match,
      online,
    }) {
      if (!s) return;
      const me = online && personal?.phase === s.phase_id ? personal : null;
      const name = (p) => people.find((q) => q.id === p)?.display_name || "—";
      const go = (value) => send({ value }, { phaseId: s.phase_id });
      const add = (...nodes) => area.append(...nodes);
      const big = (v) => el("h2", v),
        note = (v) => el("p", v);
      const btn = (label, x) => ui.button(label, () => go(x));
      const change = lastPhase !== s.phase_id;
      lastPhase = s.phase_id;
      timer.set(match.deadline);
      const key = JSON.stringify([
        s.phase_id,
        me,
        people.map((p) => p.display_name),
      ]);
      if (key === previous) {
        const progress = area.querySelector(".progress");
        if (progress) progress.textContent = s.count + " / " + people.length;
        return;
      }
      previous = key;
      area.replaceChildren();
      const labels = s.entries.length
        ? s.entries
        : people.map((p) => p.display_name);
      const size = 360 / Math.max(1, labels.length);
      const disc = el("div", "", "wheel");
      disc.style.background =
        "conic-gradient(" +
        labels
          .map(
            (v, i) =>
              "hsl(" +
              ((260 + i * 137) % 360) +
              " 70% 53%) " +
              i * size +
              "deg " +
              (i + 1) * size +
              "deg",
          )
          .join(",") +
        ")";
      labels.forEach((v, i) => {
        const a = el("span", v);
        a.style.transform = "rotate(" + ((i + 0.5) * size - 90) + "deg)";
        disc.append(a);
      });
      const angle = s.index === null ? 0 : -(s.index + 0.5) * size;
      disc.style.transform = "rotate(" + angle + "deg)";
      const frame = el("div", "", "ring");
      frame.append(disc);
      add(frame);
      if (s.index !== null) {
        const win = big(labels[s.index]);
        add(win, note("#" + s.phase_id));
        if (
          change &&
          !window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ) {
          disc.animate(
            [
              { transform: "rotate(" + (angle - 720) + "deg)" },
              { transform: "rotate(" + angle + "deg)" },
            ],
            { duration: 1400, easing: "ease-out" },
          );
          win.animate(
            [{ opacity: 0 }, { opacity: 0, offset: 0.85 }, { opacity: 1 }],
            1400,
          );
        }
      }
      if (me) {
        if (s.custom) {
          const input = el("textarea");
          input.rows = 4;
          input.placeholder = t(
            "2–32 строки, до 40 символов",
            "2–32 lines, 40 characters each",
          );
          input.value = draft || s.entries.join("\n");
          const spin = ui.button(t("Крутить", "Spin"), () => go(items()));
          function items() {
            return input.value
              .split("\n")
              .map((v) => v.trim())
              .filter(Boolean);
          }
          input.oninput = () => {
            draft = input.value;
            spin.disabled =
              items().length < 2 ||
              items().length > 32 ||
              items().some((v) => v.length > 40);
          };
          input.oninput();
          add(input, spin);
        } else add(btn(t("Крутить", "Spin"), "spin"));
      }
    },
  };
}
