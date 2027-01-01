export function mount(root, { ui, send, language, asset }) {
  const ru = language === "ru",
    t = (a, b) => (ru ? a : b),
    local = (v, i = 0) => v?.[i + (ru ? 0 : 1)] || "—";
  const el = ui.element,
    timer = ui.timer();
  let previous;
  const box = el("section", "", "studio");
  const cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  const header = el("header");
  header.append(
    cover,
    el("strong", t("Передай бомбу", "Pass the Bomb")),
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
      timer.set(null);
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
      timer.node.hidden = true;
      add(
        big(s.blast ? "💥 " + name(s.blast) : "💣 " + name(s.turn)),
        note(
          s.blast ? t("Минус одна жизнь", "One life lost") : local(s.question),
        ),
      );
      if (me && id === s.turn && !s.blast)
        add(btn(t("Передать", "Pass"), "pass"));
      add(ui.scores(people, s.life));
    },
  };
}
