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
    el("strong", t("Бункер на четверых", "Shelter: Last Two")),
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
      const group = players.map((p) => p.id);
      timer.set(match.deadline);
      const key = JSON.stringify([s.phase_id, me, group, mode, s.traits]);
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
      add(note(local(s.crisis)));
      const labels = t(
        ["Профессия", "Возраст", "Здоровье", "Хобби", "Багаж", "Факт"],
        ["Job", "Age", "Health", "Hobby", "Gear", "Fact"],
      );
      if (mode === "reveal") {
        add(big(t("Раскройте одну черту", "Reveal one trait")));
        if (me && s.alive.includes(id) && !me.sent) {
          const left = labels
            .map((_, i) => i)
            .filter((i) => !me.opened.includes(i));
          add(
            ui.choices(
              left.map((i) => labels[i] + " · " + local(me.profile[i])),
              (j) => go(left[j]),
            ),
          );
        }
      }
      if (mode === "talk") {
        add(big(t("Обсудите, кого оставить", "Debate who stays")));
        if (me && s.alive.includes(id))
          add(ui.secretCard(me.profile.map((v) => local(v)).join(" · ")));
      }
      if (mode === "vote") {
        add(big(t("Кто покинет убежище?", "Who leaves?")));
        if (me && s.alive.includes(id) && !me.sent)
          add(pick(s.alive.filter((p) => p !== id)));
      }
      if (mode === "show") add(big(t("Выбывает · ", "Out · ") + name(s.out)));
      for (const p of s.alive)
        add(
          ui.card(name(p), note(s.traits[p].map((v) => local(v)).join(" · "))),
        );
      add(ui.scores(players, s.points));
    },
  };
}
