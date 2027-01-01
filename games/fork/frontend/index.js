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
  header.append(cover, el("strong", t("Дилемма", "Tough Choice")), timer.node);
  box.append(header, area);
  root.replaceChildren(box);
  let previous,
    phase,
    choice = null;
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
      const add = (...nodes) => area.append(...nodes),
        big = (v) => el("h2", v),
        note = (v) => el("p", v);
      const group = players.map((p) => p.id);
      timer.set(match.deadline);
      const key = JSON.stringify([s.phase_id, me, group, mode]);
      if (key === previous) {
        const n = area.querySelector(".count");
        if (n) n.textContent = String(s.count);
        return;
      }
      previous = key;
      if (phase !== s.phase_id) {
        phase = s.phase_id;
        choice = null;
      }
      area.replaceChildren();
      const status = el("div", "#" + s.turn + " / " + s.limit, "status");
      if (s.count != null)
        status.append(el("span", " · ✓ "), el("b", String(s.count), "count"));
      add(status);
      const opts = [local(s.question), local(s.question, 2)];
      if (mode === "show") {
        add(big(s.majority === 2 ? t("Ничья", "Tie") : opts[s.majority]));
        opts.forEach((v, i) => add(note(v + " · " + s.tally[i])));
      } else if (me && !me.sent) {
        const draw = () => {
          area.replaceChildren(
            status,
            big(t("Что выберешь?", "What would you pick?")),
            ui.choices(
              opts,
              (i) => {
                choice = i;
                draw();
              },
              choice,
            ),
          );
          if (choice !== null)
            add(
              note(t("Что выберет большинство?", "Predict the majority")),
              ui.choices([...opts, t("Ничья", "Tie")], (i) => go([choice, i])),
            );
        };
        draw();
      } else
        add(
          big(opts.join(" / ")),
          note(t("Идёт голосование", "Voting in progress")),
        );
      add(ui.scores(players, s.points));
    },
  };
}
