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
    el("strong", t("Кто шпион?", "Spot the Spy")),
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
      if (s.mode === "talk") {
        add(big(t("Задавайте друг другу вопросы", "Question each other")));
        if (me)
          add(
            ui.secretCard(
              me.secret ? local(me.secret) : t("Вы шпион", "You are the spy"),
            ),
          );
      } else if (s.mode === "vote") {
        add(big(t("Кто шпион?", "Who is the spy?")), count());
        if (me && !me.voted) add(vote());
      } else
        add(
          big(t("Шпион • ", "Spy • ") + name(s.spy)),
          note(local(s.place)),
          ui.scores(people, s.points),
        );
    },
  };
}
