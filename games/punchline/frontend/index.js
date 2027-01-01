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
    el("strong", t("Карты против всех", "Punchline")),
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
      timer.set(match.deadline);
      const key = JSON.stringify([
        s.phase_id,
        me,
        people.map((p) => p.display_name),
      ]);
      if (key === previous) {
        const progress = area.querySelector(".progress");
        if (progress)
          progress.textContent = s.count + " / " + (people.length - 1);
        return;
      }
      previous = key;
      area.replaceChildren();
      add(
        note("#" + s.round + t(" · Судья — ", " · Judge — ") + name(s.judge)),
      );
      if (s.mode === "show") {
        add(
          big(
            s.answer
              ? local(s.prompt).replace("___", () => local(s.answer))
              : t("Время вышло", "Time is up"),
          ),
          note(name(s.winner)),
        );
      } else {
        add(big(local(s.prompt)));
        if (s.mode === "play") {
          add(el("p", s.count + " / " + (people.length - 1), "progress"));
          if (me?.hand.length) {
            add(
              ui.choices(
                me.hand.map((v) => local(v)),
                go,
              ),
            );
            const label = t("Свой ответ", "Your own answer");
            const input = el("input");
            input.placeholder = t(
              "Свой ответ · до 180 символов",
              "Your own answer · up to 180 characters",
            );
            input.setAttribute("aria-label", label);
            input.maxLength = 180;
            input.autocomplete = "off";
            const submit = ui.button(
              t("Отправить", "Submit"),
              () => go(input.value.trim()),
              true,
            );
            input.oninput = () => {
              submit.disabled = !input.value.trim();
            };
            input.onkeydown = (event) => {
              if (event.key === "Enter" && !event.isComposing) {
                event.preventDefault();
                submit.click();
              }
            };
            add(input, submit);
          } else if (me && s.judge !== id) {
            add(note(t("Ответ принят", "Answer submitted")));
          }
        } else if (me && s.judge === id)
          add(
            ui.choices(
              s.choices.map((v) => local(v)),
              go,
            ),
          );
        else for (const v of s.choices) add(note(local(v)));
      }
      add(ui.scores(people, s.points));
    },
  };
}
