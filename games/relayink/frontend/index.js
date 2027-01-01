export function mount(root, { ui, send, language, asset }) {
  const ru = language === "ru",
    t = (a, b) => (ru ? a : b);
  const el = ui.element,
    timer = ui.timer();
  let draft = "",
    strokes = [],
    lastPhase,
    previous;
  const box = el("section", "", "studio");
  const cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  const header = el("header");
  header.append(
    cover,
    el("strong", t("Испорченный рисунок", "Ink Relay")),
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
      const change = lastPhase !== s.phase_id;
      lastPhase = s.phase_id;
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
      if (change) {
        draft = "";
        strokes = [];
      }
      const view = (v) => {
        if (!Array.isArray(v)) return big(v || "…");
        const b = ui.drawingBoard();
        b.set(v);
        return b.node;
      };
      if (s.entry) {
        add(
          note(
            s.chain +
              " / " +
              people.length +
              " • " +
              s.page +
              " · " +
              name(s.entry[0]),
          ),
          view(s.entry[1]),
        );
      } else {
        add(
          note(t("Шаг ", "Step ") + (s.step + 1) + " / " + people.length),
          count(),
        );
        if (!me || me.sent) {
          add(big(t("Ждём остальных…", "Waiting for the others…")));
          return;
        }
        if (s.step) add(view(me.previous));
        if (s.step % 2) {
          const b = ui.drawingBoard((line) => {
            if (
              line.length > 1 &&
              strokes.length < 100 &&
              strokes.flat().length + line.length <= 4000
            )
              strokes.push(line);
            else {
              b.set(strokes);
              limit.hidden = false;
            }
          });
          b.set(strokes);
          const limit = note(
            t(
              "Штрих не добавлен. Уберите последний штрих.",
              "Stroke skipped. Undo a stroke.",
            ),
          );
          limit.hidden = true;
          add(
            note(t("Нарисуйте фразу", "Draw this phrase")),
            b.node,
            limit,
            ui.button(t("Отменить штрих", "Undo"), () => {
              strokes.pop();
              b.set(strokes);
            }),
            ui.button(t("Готово", "Done"), () => {
              if (strokes.length) go(strokes);
            }),
          );
        } else {
          const input = el("input");
          input.maxLength = 100;
          input.value = draft;
          input.placeholder = s.step
            ? t("Что здесь нарисовано?", "What is this?")
            : t("Придумайте фразу", "Invent a phrase");
          input.oninput = () => (draft = input.value);
          add(
            input,
            ui.button(t("Отправить", "Submit"), () => {
              if (draft.trim()) go(draft.trim());
            }),
          );
        }
      }
    },
  };
}
