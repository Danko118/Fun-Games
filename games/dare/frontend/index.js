export function mount(root, { ui, send, asset, language }) {
  const ru = language === "ru",
    t = (a, b) => (ru ? a : b),
    local = (row, i = 0) => row?.[i + (ru ? 0 : 1)] || "—";
  const el = ui.element,
    timer = ui.timer(),
    box = el("section", "", "studio"),
    header = el("header"),
    area = el("div", "", "play"),
    cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  header.append(
    cover,
    el("strong", t("Правда или действие", "Truth or Dare")),
    timer.node,
  );
  box.append(header, area);
  root.replaceChildren(box);
  let previous;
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
      const btn = (label, x) => ui.button(label, () => go(x));
      const group = players.map((p) => p.id);
      timer.set(match.deadline);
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
      add(big(name(s.actor)));
      if (s.task) add(note(local(s.task)));
      if (mode === "pick") {
        add(note(t("Правда или действие?", "Truth or dare?")));
        if (me && id === s.actor)
          add(
            btn(t("Правда", "Truth"), "truth"),
            btn(t("Действие", "Dare"), "dare"),
          );
      }
      if (mode === "perform" && me && id === s.actor)
        add(btn(t("Выполнено", "Done"), "done"));
      if (mode === "confirm") {
        add(note(t("Засчитать?", "Count it?")));
        if (me && id !== s.actor && !me.sent)
          add(btn(t("Да", "Yes"), true), btn(t("Нет", "No"), false));
      }
      if (mode !== "show" && me && id === s.actor)
        add(btn(t("Пропустить", "Pass"), "pass"));
      if (mode === "show")
        add(
          note(
            s.success
              ? t("Засчитано +1", "Accepted +1")
              : t("Без очков", "No point"),
          ),
        );
      add(ui.scores(players, s.points));
    },
  };
}
