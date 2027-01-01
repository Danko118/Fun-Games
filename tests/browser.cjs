const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const url = process.argv[2];
const click = (p, name) =>
  p.getByRole("button", { name, exact: true }).first().click();
async function run(browser) {
  const errors = [],
    frames = new Map();
  async function page(width, height) {
    const p = await browser.newPage({
      locale: "ru-RU",
      viewport: { width, height },
    });
    p.setDefaultTimeout(6000);
    p.on("pageerror", (e) => errors.push(e.message));
    frames.set(p, []);
    p.on("websocket", (ws) =>
      ws.on("framereceived", ({ payload }) =>
        frames.get(p).push(JSON.parse(payload)),
      ),
    );
    return p;
  }
  const host = await page(1320, 900),
    tv = await page(1440, 810);
  const guests = await Promise.all([1, 2, 3].map(() => page(390, 844)));
  const players = [host, ...guests],
    all = [...players, tv],
    names = ["Danko", "Арина", "Макс", "Катя"];
  await host.goto(url);
  await host.locator("input").fill(names[0]);
  await click(host, "Создать сессию");
  await host.locator(".player").first().waitFor();
  const id = new URL(host.url()).searchParams.get("join");
  assert(id);
  const get = async (path = "") =>
    (await host.request.get(url + "/api/sessions/" + id + path)).json();
  for (const [i, p] of guests.entries()) {
    await p.goto(url + "?join=" + id);
    await p.locator("input").fill(names[i + 1]);
    await click(p, "Войти в лобби");
    await host
      .locator(".player")
      .nth(i + 1)
      .waitFor();
  }
  const room = await get(),
    ids = names.map((n) => room.players.find((p) => p.display_name === n).id);
  await tv.goto(url + "?tv=" + room.tv_code);
  await tv.locator(".tvRanks .row").first().waitFor();
  for (const [i, title] of [
    "Передай бомбу",
    "Кто шпион?",
    "Карты против всех",
    "Испорченный рисунок",
    "Король вечеринки",
    "Кубики",
    "Колесо фортуны",
    "Генератор команд",
    "Карты против всех",
    "Король вечеринки",
    "Под прикрытием",
    "Дилемма",
    "Я никогда не…",
    "Анонимка",
    "Объясни за минуту",
    "Реакция",
    "Правда или действие",
    "Бункер на четверых",
    "Под прикрытием",
    "Дилемма",
    "Я никогда не…",
    "Анонимка",
    "Объясни за минуту",
    "Правда или действие",
    "Покер · Техасский холдем",
    "Дурак",
    "Дурак",
  ].entries()) {
    if (process.env.CARDS_ONLY && i < 24) continue;
    console.log(title);
    const tool = i >= 5 && i <= 7;
    await host.locator(".kindSwitch button").nth(+tool).click();
    await click(host, tool ? "Все инструменты" : "Все игры");
    await host
      .locator(".libraryCard")
      .filter({ hasText: title })
      .first()
      .click();
    const adult = i === 8 || i === 9 || (i >= 18 && i < 24);
    if (adult || i === 2 || i === 4) {
      const packs = host
        .locator("select")
        .filter({ has: host.locator('option[value="after_dark"]') });
      await packs.waitFor();
      assert.equal(await packs.inputValue(), "party");
      if (adult) {
        await packs.selectOption("after_dark");
        assert.match(
          await packs.locator("option:checked").innerText(),
          /^18\+/,
        );
      }
    }
    if (i >= 25) {
      const mode = host.getByLabel("Вариант / Variant");
      const deck = host.getByLabel("Колода / Deck");
      await mode.waitFor();
      assert.equal(await mode.inputValue(), "Подкидной / Throw-in");
      assert.equal(await deck.inputValue(), "36");
      if (i === 26) {
        await mode.selectOption("Переводной / Transfer");
        await deck.selectOption("52");
      }
    }
    await click(host, tool ? "Запустить инструмент" : "Начать игру");
    await Promise.all(
      all.map((p) =>
        p.locator(".studio strong").filter({ hasText: title }).waitFor(),
      ),
    );
    for (const screen of all) {
      assert.equal(await screen.locator(".studio .age").count(), Number(adult));
    }
    const play = (p) => p.locator(".studio .play");
    if (i === 0) {
      const holder = players.find((p) =>
        frames
          .get(p)
          .some(
            (f) =>
              f.type === "game.state" &&
              f.payload.turn === ids[players.indexOf(p)],
          ),
      );
      assert(holder);
      await click(holder, "Передать");
      await play(holder).locator("button").waitFor({ state: "detached" });
    }
    if (i === 1) {
      await click(host, "Показать секрет");
      const secret = await host.locator(".secret p").textContent();
      await host.reload();
      await click(host, "Показать секрет");
      assert.equal(await host.locator(".secret p").textContent(), secret);
    }
    if (i === 2 || i === 8) {
      const custom = "Розовый гусь $& " + i;
      const field = play(guests[0]).getByLabel("Свой ответ");
      await field.fill(custom);
      await play(guests[1]).locator("button").first().click();
      await play(host).getByText("1 / 3").waitFor();
      assert.equal(await field.inputValue(), custom);
      await click(guests[0], "Отправить");
      await play(guests[0]).getByText("Ответ принят").waitFor();
      await play(host).getByText("2 / 3").waitFor();
      for (const viewer of [host, tv]) {
        assert(!JSON.stringify(frames.get(viewer)).includes(custom));
      }
      await play(guests[2]).locator("button").first().click();
      await play(tv).getByText(custom, { exact: true }).waitFor();
      await click(host, custom);
      await play(tv).locator("h2").filter({ hasText: custom }).waitFor();
      await play(tv).getByText(names[1], { exact: true }).first().waitFor();
    }
    if (i === 3) {
      for (const [j, p] of players.entries()) {
        await play(p)
          .locator("input")
          .fill("Кот " + j);
        await click(p, "Отправить");
      }
      await play(host).locator("canvas").waitFor();
      await play(host).getByText("Кот 3").waitFor();
    }
    if (i === 4 || i === 9) {
      for (const p of players) await play(p).locator("button").first().click();
      await play(tv).getByText(/♛/).waitFor();
    }
    if (i === 5) {
      await click(host, "Бросить");
      await play(tv).locator(".dice img").nth(1).waitFor();
    }
    if (i === 6) {
      await click(host, "Крутить");
      await play(tv).locator("h2").waitFor();
    }
    if (i === 7) {
      await click(host, "Перемешать");
      await play(tv).locator("li").nth(3).waitFor();
    }
    if (title === "Под прикрытием") {
      await click(host, "Показать секрет");
      assert(await play(host).locator(".secret p").textContent());
      assert.equal(await play(tv).locator(".secret").count(), 0);
    }
    if (title === "Дилемма") {
      for (const p of players) {
        await play(p).locator(".choices button").first().click();
        await play(p)
          .locator(".choices")
          .nth(1)
          .locator("button")
          .first()
          .click();
      }
      await play(tv).getByText(/ · 4$/).first().waitFor();
    }
    if (title === "Я никогда не…") {
      for (const p of players) await click(p, "Было");
      await play(tv).getByText("Было · 4").waitFor();
    }
    if (title === "Анонимка") {
      for (const [j, p] of players.entries()) {
        await play(p)
          .locator("input")
          .fill("Текст " + j);
        await click(p, "Отправить");
      }
      await play(tv).getByText("Кто это написал?").waitFor();
      for (const p of players)
        await play(p).locator(".choices button").first().click();
      await play(tv)
        .getByText("Кто это написал?")
        .waitFor({ state: "detached" });
    }
    if (title === "Объясни за минуту") {
      const leader =
        players[ids.indexOf(frames.get(tv).at(-1).game_state.leader)];
      await click(leader, "Начать");
      await click(leader, "Угадано");
      await play(tv).getByText("Угадано · 1").waitFor();
      await click(leader, "Пропустить");
    }
    if (title === "Реакция") {
      for (const p of players) {
        const pad = play(p).locator(".pad");
        await pad.scrollIntoViewIfNeeded();
        const box = await pad.boundingBox();
        await p.mouse.move(box.x + 20, box.y + 20);
        await p.mouse.down();
        await play(p).getByText("Держу").waitFor();
      }
      await play(tv).locator(".go").waitFor({ timeout: 10000 });
      for (const p of players) await p.mouse.up();
      await play(tv).getByText(/ мс$/).first().waitFor();
    }
    if (title === "Правда или действие") {
      const actor =
        players[ids.indexOf(frames.get(tv).at(-1).game_state.actor)];
      await click(actor, "Действие");
      await click(actor, "Выполнено");
      for (const p of players) if (p !== actor) await click(p, "Да");
      await play(tv).getByText("Засчитано +1").waitFor();
    }
    if (title === "Бункер на четверых") {
      for (const p of players)
        await play(p).locator(".choices button").first().click();
      await play(tv).getByText("Обсудите, кого оставить").waitFor();
    }
    if (i >= 24) {
      const size = i === 24 ? 2 : 6;
      const pocket = (p) => play(p).locator(".pocket img");
      const snapshot = () => frames.get(tv).at(-1).game_state;
      const actor = () => players[ids.indexOf(snapshot().turn)];
      const hands = [];
      for (const player of players) {
        await pocket(player)
          .nth(size - 1)
          .waitFor();
        const cards = await pocket(player).evaluateAll((imgs) =>
          imgs.map((img) => img.alt),
        );
        assert.equal(cards.length, size);
        hands.push(...cards);
      }
      assert.equal(new Set(hands).size, 4 * size);
      for (const card of hands)
        assert(!JSON.stringify(snapshot()).includes('"' + card + '"'));
      if (process.env.SHOTS) {
        const mobile = actor() === host ? guests[0] : actor();
        await mobile.setViewportSize({ width: 320, height: 740 });
        await play(mobile).locator(".pocket img").first().waitFor();
        await mobile
          .locator(".studio")
          .screenshot({ path: process.env.SHOTS + "/cards" + i + ".png" });
        assert(
          await mobile.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        );
        await mobile.setViewportSize({ width: 390, height: 844 });
      }
      const guest = guests[0];
      await guest.reload();
      await pocket(guest)
        .nth(size - 1)
        .waitFor();
      assert.deepEqual(
        await pocket(guest).evaluateAll((imgs) => imgs.map((img) => img.alt)),
        hands.slice(size, size * 2),
      );
      if (i === 24) {
        const folded = actor();
        await click(folded, "Пас");
        await play(tv).locator(".info").filter({ hasText: "Пас" }).waitFor();
        for (let j = 0; j < 3; j++) {
          const current = players.find((p) => p === actor());
          await play(current)
            .locator(".actions button")
            .filter({ hasText: /Колл|Чек/ })
            .click();
          await play(current)
            .locator(".actions")
            .first()
            .waitFor({ state: "detached" });
          await play(tv)
            .locator(".seat.active")
            .filter({ hasNotText: names[players.indexOf(current)] })
            .waitFor();
        }
        await play(tv).locator(".felt img").nth(2).waitFor();
        assert.equal(snapshot().street, 1);
        for (let j = 0; j < 3; j++) {
          const current = actor();
          await play(current)
            .locator(".actions button")
            .filter({ hasText: /Олл-ин|Колл/ })
            .first()
            .click();
          await play(current)
            .locator(".actions")
            .first()
            .waitFor({ state: "detached" });
          if (j < 2)
            await play(tv)
              .locator(".seat.active")
              .filter({ hasNotText: names[players.indexOf(current)] })
              .waitFor();
        }
        await play(tv).locator(".reveal img").nth(5).waitFor();
        assert.equal(Object.keys(snapshot().show).length, 3);
        assert(!snapshot().show[ids[players.indexOf(folded)]]);
      } else {
        assert.equal(snapshot().deck, i === 26 ? 28 : 12);
        assert.equal(snapshot().transfer, i === 26);
        const held = (pid) =>
          hands.slice(ids.indexOf(pid) * size, (ids.indexOf(pid) + 1) * size);
        const defense = held(snapshot().defender);
        const match = held(snapshot().attacker).findIndex((card) =>
          defense.some((v) => v.split("-")[1] === card.split("-")[1]),
        );
        await play(actor())
          .locator(".pocket button:enabled")
          .nth(Math.max(0, match))
          .click();
        await play(tv).locator(".pile img").waitFor();
        if (i === 26) {
          const defender = actor();
          await play(defender).getByText("Беру", { exact: true }).waitFor();
          const buttons = play(defender).locator(".transfers button");
          assert.equal((await buttons.count()) > 0, match >= 0);
          if (match >= 0) {
            await buttons.first().click();
            await play(tv).locator(".pile").nth(1).waitFor();
            assert.notEqual(actor(), defender);
          }
        }
        await click(actor(), "Беру");
        await play(tv)
          .getByText(/ берёт$/)
          .waitFor();
        for (let j = 0; j < 3; j++) {
          const current = actor();
          await click(current, "Пас");
          await play(tv)
            .locator(".seat.active")
            .filter({ hasText: names[players.indexOf(current)] })
            .waitFor({ state: "detached" });
        }
        await play(tv).locator(".pile").first().waitFor({ state: "detached" });
        assert.equal(snapshot().number, 2);
      }
    }
    assert(
      !frames
        .get(tv)
        .some((f) =>
          /"(hand|secret|previous|votes|profile|word|ballots|guesses)"\s*:/.test(
            JSON.stringify(f.game_state || {}),
          ),
        ),
    );
    await click(host, tool ? "Закрыть инструмент" : "Остановить игру");
    await click(host, "Подтвердить");
    await host.locator(".kindSwitch").waitFor();
  }
  assert.deepEqual(errors, []);
  assert.deepEqual((await get("/results")).results, []);
  console.log(
    process.env.CARDS_ONLY
      ? "Card tables PASS"
      : "18 modules, 27 scenarios PASS",
  );
}
(async () => {
  const browser = await chromium.launch({
    channel: process.env.BROWSER || "chrome",
    headless: true,
  });
  try {
    await run(browser);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
