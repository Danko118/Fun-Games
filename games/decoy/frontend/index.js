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
    el("strong", t("Под прикрытием", "Odd Word")),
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
      const pick = (ids) =>
        ui.playerPicker(
          players.filter((p) => ids.includes(p.id)),
          go,
        );
      const group = players.map((p) => p.id),
        other = group.filter((p) => p !== id);
      const waiting = () => add(note(t("Ответ принят", "Submitted")));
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
      if (mode === "talk") {
        add(
          big(t("Дайте по одной ассоциации", "Give one clue each")),
          note(t("Не произносите своё слово", "Keep your word secret")),
        );
        if (me) add(ui.secretCard(local(me.word)));
      } else if (mode === "vote") {
        add(big(t("У кого другое слово?", "Who has the odd word?")));
        if (me && !me.sent) add(pick(other));
        else if (me) waiting();
      } else
        add(
          big(
            (s.caught ? t("Найден", "Caught") : t("Ускользнул", "Escaped")) +
              " · " +
              name(s.outsider),
          ),
          note(local(s.common) + " / " + local(s.odd)),
        );
      add(ui.scores(players, s.points));
    },
  };
}
