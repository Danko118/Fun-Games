export function mount(root, { ui, send, asset, language, signal: abort }) {
  const ru = language === "ru",
    t = (a, b) => (ru ? a : b);
  const el = ui.element,
    timer = ui.timer(),
    box = el("section", "", "studio"),
    header = el("header"),
    area = el("div", "", "play"),
    cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  header.append(cover, el("strong", t("Реакция", "Quick Release")), timer.node);
  box.append(header, area);
  root.replaceChildren(box);
  let previous;
  let release = null;
  const lift = (e) => {
    if (e.type === "keyup" && e.code !== "Space") return;
    if (e.isPrimary === false) return;
    const sendRelease = release;
    release = null;
    sendRelease?.();
  };
  for (const type of ["pointerup", "pointercancel", "keyup", "blur"])
    window.addEventListener(type, lift, { signal: abort });
  return {
    update({
      state: s,
      personal,
      participants: players,
      playerId: id,
      match,
      online,
    }) {
      if (!s) return;
      if (
        match.environment_id === "after_dark" &&
        !header.querySelector(".age")
      )
        header.prepend(el("span", "18+", "age"));
      const me = online && personal?.phase === s.phase_id ? personal : null;
      const mode = s.mode,
        go = (value) => send({ value }, { phaseId: s.phase_id });
      const name = (p) => players.find((q) => q.id === p)?.display_name || "—";
      const add = (...nodes) => area.append(...nodes),
        big = (v) => el("h2", v),
        note = (v) => el("p", v);
      const group = players.map((p) => p.id);
      timer.set(mode === "ready" || mode === "show" ? match.deadline : null);
      if (me?.held) release = () => go("release");
      if (mode === "show") release = null;
      const key = JSON.stringify([s.phase_id, me, group, mode]);
      if (key === previous) {
        const n = area.querySelector(".count");
        if (n) n.textContent = String(s.count);
        return;
      }
      previous = key;
      area.replaceChildren();
      const status = el("div", "#" + s.turn + " / " + s.limit, "status");
      if (s.count != null)
        status.append(el("span", " · ✓ "), el("b", String(s.count), "count"));
      add(status);
      if (mode === "show") {
        add(big(s.first ? name(s.first) : t("Нет победителя", "No winner")));
        for (const [p, ms] of Object.entries(s.times))
          add(note(name(p) + " · " + ms + t(" мс", " ms")));
        if (s.early.length)
          add(
            note(
              t("Фальстарт · ", "Too early · ") + s.early.map(name).join(", "),
            ),
          );
      } else {
        const signal = {
          ready: t("Зажмите кнопку", "Hold the button"),
          wait: t("Держите…", "Keep holding…"),
          fake: t("НЕ отпускайте!", "Do NOT release!"),
          go: t("ОТПУСКАЙТЕ!", "RELEASE!"),
        };
        add(
          el(
            "h2",
            me?.early ? t("Фальстарт", "Too early") : signal[mode],
            "light " + mode,
          ),
        );
        if (me && !me.early) {
          const pad = el(
            "button",
            me.held ? t("Держу", "Holding") : t("Зажать", "Hold"),
            "pad",
          );
          pad.type = "button";
          pad.oncontextmenu = (e) => e.preventDefault();
          pad.onpointerdown = (e) => {
            if (e.isPrimary && mode === "ready" && !me.held) {
              e.preventDefault();
              box.setPointerCapture(e.pointerId);
              release = () => go("release");
              go("hold");
            }
          };
          pad.onkeydown = (e) => {
            if (
              e.code === "Space" &&
              !e.repeat &&
              mode === "ready" &&
              !me.held
            ) {
              e.preventDefault();
              release = () => go("release");
              go("hold");
            }
          };
          add(pad);
        }
      }
      add(ui.scores(players, s.points));
    },
  };
}
