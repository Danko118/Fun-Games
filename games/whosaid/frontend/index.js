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
  header.append(cover, el("strong", t("Анонимка", "Who Said It?")), timer.node);
  box.append(header, area);
  root.replaceChildren(box);
  let previous,
    phase,
    draft = "";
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
      const input = (label, action) => {
        const field = el("input");
        field.placeholder = label;
        field.setAttribute("aria-label", label);
        field.maxLength = 160;
        field.value = draft;
        const button = ui.button(
          action,
          () => go(field.value.trim()),
          !draft.trim(),
        );
        field.oninput = () => {
          draft = field.value;
          button.disabled = !draft.trim();
        };
        add(field, button);
      };
      const waiting = () => add(note(t("Ответ принят", "Submitted")));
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
        draft = "";
      }
      area.replaceChildren();
      const status = el("div", "#" + s.turn + " / " + s.limit, "status");
      if (s.count != null)
        status.append(el("span", " · ✓ "), el("b", String(s.count), "count"));
      add(status);
      add(big(local(s.question)));
      if (mode === "write") {
        if (me && !me.sent)
          input(t("Ваш ответ", "Your reply"), t("Отправить", "Submit"));
        else if (me) waiting();
      } else if (s.reply) {
        add(note(s.number + " / " + s.total), big("«" + s.reply + "»"));
        if (mode === "show") add(note(name(s.author)));
        else {
          add(note(t("Кто это написал?", "Who wrote this?")));
          if (me && !me.sent) add(pick(group));
          else if (me) waiting();
        }
      } else add(note(t("Мало ответов", "Not enough replies")));
      add(ui.scores(players, s.points));
    },
  };
}
