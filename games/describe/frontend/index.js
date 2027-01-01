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
    el("strong", t("Объясни за минуту", "One Minute")),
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
      add(big(t("Объясняет · ", "Clue giver · ") + name(s.leader)));
      if (mode === "ready" && me && id === s.leader)
        add(btn(t("Начать", "Start"), "start"));
      if (mode === "play" && me?.word)
        add(
          big(local(me.word)),
          btn(t("Угадано", "Correct"), "hit"),
          btn(t("Пропустить", "Skip"), "skip"),
        );
      add(
        note(t("Угадано · ", "Correct · ") + s.hits),
        ui.teams(
          s.groups.map((ids, i) => ({
            name: t("Команда ", "Team ") + (i + 1),
            players: players.filter((p) => ids.includes(p.id)),
          })),
        ),
      );
      add(ui.scores(players, s.points));
    },
  };
}
