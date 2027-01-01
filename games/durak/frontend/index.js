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
  header.append(cover, el("strong", t("Дурак", "Durak")), timer.node);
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
      header.querySelector("strong").textContent =
        (s.transfer
          ? t("Дурак · Переводной", "Transfer Durak")
          : t("Дурак · Подкидной", "Throw-in Durak")) +
        " · " +
        s.size;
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
      const suits = { clubs: "♣", spades: "♠", hearts: "♥", diamonds: "♦" };
      const stages = t(
        {
          attack: "Атака",
          throw: "Подкинуть",
          defend: "Защита",
          beaten: "Бито",
          taken: "Забирает",
          end: "Итог",
        },
        {
          attack: "Attack",
          throw: "Throw in",
          defend: "Defend",
          beaten: "Beaten",
          taken: "Picking up",
          end: "Result",
        },
      );
      status.append(
        info("#" + s.number + " · " + t("Колода ", "Deck ") + s.deck),
        info(
          t("Козырь ", "Trump ") +
            suits[s.trump] +
            " · " +
            s.table.length +
            " / " +
            s.limit,
        ),
      );
      const layout = el("div", "", "layout");
      if (s.bottom) {
        const trump = ui.hand([s.bottom]);
        trump.classList.add("trump");
        layout.append(trump);
      }
      for (const [index, pair] of s.table.entries()) {
        const pile = ui.hand(pair);
        pile.classList.add("pile");
        if (s.target === index) pile.classList.add("target");
        layout.append(pile);
      }
      felt.append(info(name(s.attacker) + " → " + name(s.defender)), layout);
      if (s.taking) felt.append(info(name(s.defender) + t(" берёт", " takes")));
      turn.textContent =
        s.mode === "end"
          ? s.loser
            ? t("Дурак · ", "Last holding cards · ") + name(s.loser)
            : t("Ничья", "Draw")
          : stages[s.mode] +
            (s.turn
              ? " · " + (mine ? t("ваш ход", "your turn") : name(s.turn))
              : "");
      if (me?.hand.length) {
        const row = ui.hand(
          me.hand,
          mine ? (i) => go("play", { card: me.hand[i] }) : undefined,
        );
        row.classList.add("pocket");
        row.querySelectorAll("button").forEach((b, i) => {
          b.disabled = !me.legal.includes(me.hand[i]);
        });
        controls.append(row);
      }
      if (mine && s.mode === "defend") {
        if (me.transfers.length) {
          const actions = el("div", "", "actions transfers");
          for (const card of me.transfers) {
            const [suit, rank] = card.split("-");
            const label =
              t("Перевести ", "Transfer ") +
              rank.toUpperCase() +
              suits[suit] +
              " → " +
              name(me.recipient);
            actions.append(ui.button(label, () => go("transfer", { card })));
          }
          controls.append(actions);
        }
        controls.append(ui.button(t("Беру", "Take"), () => go("take")));
      }
      if (mine && s.mode === "throw")
        controls.append(ui.button(t("Пас", "Pass"), () => go("pass")));
      for (const p of players)
        addPlayer(
          p,
          p.id === s.defender
            ? t("Защита", "Defense")
            : p.id === s.attacker
              ? t("Атака", "Attack")
              : "",
          s.counts[p.id] + " ▰",
        );
    },
  };
}
