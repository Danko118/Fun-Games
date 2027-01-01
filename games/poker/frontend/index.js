export function mount(root, { ui, send, asset, language }) {
  const t = (ru, en) => (language === "ru" ? ru : en),
    el = ui.element,
    timer = ui.timer();
  const box = el("section", "", "studio"),
    header = el("header"),
    area = el("div", "", "play"),
    cover = el("img");
  cover.src = asset("cover.svg");
  cover.alt = "";
  header.append(
    cover,
    el("strong", t("Покер · Техасский холдем", "Texas Hold’em")),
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
      timer.set(match.deadline);
      const me = personal?.phase === s.phase_id ? personal : null;
      const mine = online && me && s.turn === id;
      const key = JSON.stringify([
        s.phase_id,
        me,
        online,
        players.map((p) => [p.display_name, p.connected]),
      ]);
      if (key === previous) return;
      previous = key;
      const name = (p) => players.find((q) => q.id === p)?.display_name || "—";
      const go = (move, data = {}) =>
        send({ move, ...data }, { phaseId: s.phase_id });
      const felt = el("div", "", "felt"),
        seats = el("div", "", "seats"),
        controls = el("div", "", "controls");
      const status = el("div", "", "status"),
        turn = el("h2", "", "turn");
      const info = (str) => el("div", str, "info");
      const addPlayer = (p, tag, details) => {
        const active = s.turn === p.id;
        const row = el("div", "", "seat" + (active ? " active" : ""));
        row.append(
          el(
            "strong",
            (active ? "▶ " : "") +
              (p.connected ? "" : "○ ") +
              p.display_name +
              (p.id === id ? t(" · вы", " · you") : ""),
          ),
          el("small", tag),
          el("span", details),
        );
        seats.append(row);
      };
      area.replaceChildren(status, felt, turn, controls, seats);
      const streets = t(
        ["Префлоп", "Флоп", "Тёрн", "Ривер", "Итоги"],
        ["Preflop", "Flop", "Turn", "River", "Results"],
      );
      const ranks = t(
        [
          "Старшая карта",
          "Пара",
          "Две пары",
          "Тройка",
          "Стрит",
          "Флеш",
          "Фулл-хаус",
          "Каре",
          "Стрит-флеш",
        ],
        [
          "High card",
          "Pair",
          "Two pair",
          "Three of a kind",
          "Straight",
          "Flush",
          "Full house",
          "Quads",
          "Straight flush",
        ],
      );
      status.append(
        info("#" + s.number + " / " + s.limit + " · " + streets[s.street]),
        info(t("Блайнды 5 / 10", "Blinds 5 / 10")),
      );
      felt.append(el("strong", t("Банк · ", "Pot · ") + s.pot));
      const board = ui.hand(s.board);
      for (let i = s.board.length; i < 5; i++)
        board.append(el("div", "", "slot"));
      felt.append(board);
      if (s.last && s.street !== 4) {
        const [p, m, v] = s.last;
        felt.append(
          info(
            name(p) +
              " · " +
              {
                call: t("Уравнял до ", "Called to ") + v,
                check: t("Чек", "Check"),
                raise: t("Ставка до ", "Bet to ") + v,
                fold: t("Пас", "Fold"),
              }[m],
          ),
        );
      }
      for (const p of players) {
        const i = p.id;
        const role = [
          i === s.dealer ? "D" : "",
          i === s.small ? "SB" : "",
          i === s.big ? "BB" : "",
        ]
          .filter(Boolean)
          .join(" ");
        const label = !s.live.includes(i)
          ? s.stack[i]
            ? t("Пас", "Folded")
            : t("Выбыл", "Out")
          : s.street === 4
            ? ""
            : (!s.stack[i] ? t("Олл-ин ", "All-in ") : "") + (s.bets[i] || "");
        addPlayer(p, role + " " + label, "● " + s.stack[i]);
      }
      if (s.street === 4) {
        turn.textContent = t("Выплаты", "Payouts");
        for (const pot of s.pots)
          controls.append(
            el("b", pot.winners.map(name).join(" + ") + " · " + pot.amount),
          );
        const reveal = el("div", "", "reveal");
        for (const [p, v] of Object.entries(s.show)) {
          const group = el("div");
          group.append(
            el("strong", name(p)),
            ui.hand(v.cards),
            info(ranks[v.rank]),
          );
          reveal.append(group);
        }
        felt.append(reveal);
      } else {
        turn.textContent = mine
          ? t("Ваш ход", "Your turn")
          : t("Ход · ", "To act · ") + name(s.turn);
        if (me?.hand.length) {
          const cards = ui.hand(me.hand);
          cards.classList.add("pocket");
          controls.append(cards);
        }
        if (mine && me.options) {
          const { call, minimum, maximum } = me.options;
          const actions = el("div", "", "actions");
          actions.append(
            ui.button(t("Пас", "Fold"), () => go("fold")),
            ui.button(
              call ? t("Колл ", "Call ") + call : t("Чек", "Check"),
              () => go("call"),
            ),
          );
          controls.append(actions);
          if (minimum !== null) {
            const line = el("div", "", "actions");
            const input = el("input");
            input.type = "number";
            input.min = minimum;
            input.max = maximum;
            input.step = 1;
            input.value = minimum;
            input.setAttribute("aria-label", t("Ставка до", "Raise to"));
            const raise = ui.button(t("Рейз до", "Raise to"), () => {
              if (input.reportValidity())
                go("raise", { to: input.valueAsNumber });
            });
            input.required = true;
            if (minimum < maximum) line.append(raise, input);
            line.append(
              ui.button(t("Олл-ин ", "All-in ") + maximum, () =>
                go("raise", { to: maximum }),
              ),
            );
            controls.append(line);
          }
        }
      }
    },
  };
}
