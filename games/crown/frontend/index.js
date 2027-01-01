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
    el("strong", t("Король вечеринки", "Party Royalty")),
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
      if (match.environment_id === "after_dark" && !header.querySelector(".age")) {
        const badge = el("span", "18+", "age");
        badge.title = t("После полуночи", "After Dark");
        header.prepend(badge);
      }
      const me = online && personal?.phase === s.phase_id ? personal : null;
      const name = (p) => people.find((q) => q.id === p)?.display_name || "—";
      const go = (value) => send({ value }, { phaseId: s.phase_id });
      const add = (...nodes) => area.append(...nodes);
      const big = (v) => el("h2", v),
        note = (v) => el("p", v);
      const count = () => el("p", s.count + " / " + people.length, "progress");
      const vote = () =>
        ui.playerPicker(
          people.filter((p) => p.id !== id),
          go,
        );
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
      add(big("#" + s.round + " · " + local(s.question)), count());
      if (me && !me.voted && !s.show) add(vote());
      for (const [q, ids] of s.titles.slice().reverse())
        add(
          note("♛ " + local(q, 2) + " · " + (ids.map(name).join(", ") || "—")),
        );
      add(ui.scores(people, s.points));
    },
  };
}
