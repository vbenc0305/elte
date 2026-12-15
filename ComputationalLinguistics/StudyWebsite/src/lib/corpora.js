// Text material for the Week 3 sections (all public-domain excerpts or hand-written teaching text).

/* ------------------------------------------------------------------ literary excerpts (Markov, collocations, stylometry) */
export const AUTHORS = [
  {
    id: 'shakespeare', emoji: '🎭', name: 'Shakespeare', work: 'Hamlet, III.1', color: '#ff6bd6',
    text: `To be, or not to be, that is the question: Whether 'tis nobler in the mind to suffer The slings and arrows of outrageous fortune, Or to take arms against a sea of troubles And by opposing end them. To die, to sleep, No more; and by a sleep to say we end The heart-ache and the thousand natural shocks That flesh is heir to: 'tis a consummation Devoutly to be wished. To die, to sleep; To sleep, perchance to dream. Ay, there's the rub: For in that sleep of death what dreams may come, When we have shuffled off this mortal coil, Must give us pause. There's the respect That makes calamity of so long life. For who would bear the whips and scorns of time, The oppressor's wrong, the proud man's contumely, The pangs of despised love, the law's delay, The insolence of office, and the spurns That patient merit of the unworthy takes, When he himself might his quietus make With a bare bodkin? Who would fardels bear, To grunt and sweat under a weary life, But that the dread of something after death, The undiscovered country, from whose bourn No traveller returns, puzzles the will, And makes us rather bear those ills we have Than fly to others that we know not of? Thus conscience does make cowards of us all, And thus the native hue of resolution Is sicklied o'er with the pale cast of thought, And enterprises of great pith and moment With this regard their currents turn awry And lose the name of action.`,
  },
  {
    id: 'austen', emoji: '🫖', name: 'Austen', work: 'Pride and Prejudice, ch. 1', color: '#36e2ff',
    text: `It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife. However little known the feelings or views of such a man may be on his first entering a neighbourhood, this truth is so well fixed in the minds of the surrounding families, that he is considered the rightful property of some one or other of their daughters. "My dear Mr. Bennet," said his lady to him one day, "have you heard that Netherfield Park is let at last?" Mr. Bennet replied that he had not. "But it is," returned she; "for Mrs. Long has just been here, and she told me all about it." Mr. Bennet made no answer. "Do you not want to know who has taken it?" cried his wife impatiently. "You want to tell me, and I have no objection to hearing it." This was invitation enough. "Why, my dear, you must know, Mrs. Long says that Netherfield is taken by a young man of large fortune from the north of England; that he came down on Monday in a chaise and four to see the place, and was so much delighted with it, that he agreed with Mr. Morris immediately; that he is to take possession before Michaelmas, and some of his servants are to be in the house by the end of next week."`,
  },
  {
    id: 'carroll', emoji: '🐇', name: 'Carroll', work: "Alice's Adventures in Wonderland, ch. 1", color: '#ffd23f',
    text: `Alice was beginning to get very tired of sitting by her sister on the bank, and of having nothing to do: once or twice she had peeped into the book her sister was reading, but it had no pictures or conversations in it, "and what is the use of a book," thought Alice "without pictures or conversations?" So she was considering in her own mind (as well as she could, for the hot day made her feel very sleepy and stupid), whether the pleasure of making a daisy-chain would be worth the trouble of getting up and picking the daisies, when suddenly a White Rabbit with pink eyes ran close by her. There was nothing so very remarkable in that; nor did Alice think it so very much out of the way to hear the Rabbit say to itself, "Oh dear! Oh dear! I shall be late!" But when the Rabbit actually took a watch out of its waistcoat-pocket, and looked at it, and then hurried on, Alice started to her feet, for it flashed across her mind that she had never before seen a rabbit with either a waistcoat-pocket, or a watch to take out of it, and burning with curiosity, she ran across the field after it, and fortunately was just in time to see it pop down a large rabbit-hole under the hedge.`,
  },
  {
    id: 'doyle', emoji: '🔎', name: 'Doyle', work: 'A Scandal in Bohemia', color: '#5cff9d',
    text: `To Sherlock Holmes she is always the woman. I have seldom heard him mention her under any other name. In his eyes she eclipses and predominates the whole of her sex. It was not that he felt any emotion akin to love for Irene Adler. All emotions, and that one particularly, were abhorrent to his cold, precise but admirably balanced mind. He was, I take it, the most perfect reasoning and observing machine that the world has seen, but as a lover he would have placed himself in a false position. He never spoke of the softer passions, save with a gibe and a sneer. They were admirable things for the observer, excellent for drawing the veil from men's motives and actions. But for the trained reasoner to admit such intrusions into his own delicate and finely adjusted temperament was to introduce a distracting factor which might throw a doubt upon all his mental results. Grit in a sensitive instrument, or a crack in one of his own high-power lenses, would not be more disturbing than a strong emotion in a nature such as his. And yet there was but one woman to him, and that woman was the late Irene Adler, of dubious and questionable memory.`,
  },
]

export const MASHUP = AUTHORS.map((a) => a.text).join(' ')

/** "Who wrote it?" challenge: other passages by the same four authors. */
export const MYSTERY_TEXTS = [
  {
    author: 'shakespeare',
    text: `Tomorrow, and tomorrow, and tomorrow, Creeps in this petty pace from day to day, To the last syllable of recorded time; And all our yesterdays have lighted fools The way to dusty death. Out, out, brief candle! Life's but a walking shadow, a poor player That struts and frets his hour upon the stage And then is heard no more. It is a tale Told by an idiot, full of sound and fury, Signifying nothing.`,
  },
  {
    author: 'austen',
    text: `Emma Woodhouse, handsome, clever, and rich, with a comfortable home and happy disposition, seemed to unite some of the best blessings of existence; and had lived nearly twenty-one years in the world with very little to distress or vex her. She was the youngest of the two daughters of a most affectionate, indulgent father; and had, in consequence of her sister's marriage, been mistress of his house from a very early period. Her mother had died too long ago for her to have more than an indistinct remembrance of her caresses.`,
  },
  {
    author: 'carroll',
    text: `"Curiouser and curiouser!" cried Alice (she was so much surprised, that for the moment she quite forgot how to speak good English); "now I'm opening out like the largest telescope that ever was! Good-bye, feet!" (for when she looked down at her feet, they seemed to be almost out of sight, they were getting so far off). "Oh, my poor little feet, I wonder who will put on your shoes and stockings for you now, dears? I'm sure I shan't be able!"`,
  },
  {
    author: 'doyle',
    text: `I had called upon my friend, Mr. Sherlock Holmes, one day in the autumn of last year and found him in deep conversation with a very stout, florid-faced, elderly gentleman with fiery red hair. With an apology for my intrusion, I was about to withdraw when Holmes pulled me abruptly into the room and closed the door behind me. "You could not possibly have come at a better time, my dear Watson," he said cordially.`,
  },
]

export const FUNCTION_WORDS = new Set(
  `i me my myself we our ours ourselves you your yours yourself he him his himself she her hers herself it its itself they them their theirs themselves what which who whom this that these those am is are was were be been being have has had having do does did doing a an the and but if or because as until while of at by for with about against between into through during before after above below to from up down in out on off over under again further then once here there when where why how all any both each few more most other some such no nor not only own same so than too very s t can will just don should now would could shall may might must`.split(/\s+/),
)

/* ------------------------------------------------------------------ the textbook mini corpus for the probability lab */
export const MINI_CORPUS = `the cat sat on the mat
the cat saw the dog
the dog sat on the rug
a dog saw a cat
the cat ate the fish
the dog ate the bone
the cat sat on the rug
a cat sat on a mat
the dog saw the cat
the fish sat on the mat`

/** San Francisco problem: "francisco" is frequent but only ever follows "san"; "glasses" is rarer but follows many words. */
export const SF_CORPUS = `we flew to san francisco
san francisco is foggy
i love san francisco
she lives in san francisco
san francisco has steep hills
they visited san francisco in june
san francisco is expensive
he left san francisco
san francisco never sleeps
i lost my reading glasses
he cleaned his new glasses
she wears red glasses
my old glasses are broken
these glasses are mine
we bought dark glasses
my glasses fell down
i can not see without my glasses
my coffee is cold
my cat is sleepy
my friend lives in paris`

/* ------------------------------------------------------------------ language identification */
export const LANGS = [
  { id: 'en', name: 'English', flag: '🇬🇧', text: `The quick brown fox jumps over the lazy dog, and the children were playing in the garden while their parents were talking about the weather on the terrace. People often say that language is the most important invention of mankind, because with words we can share what we think, what we know and what we feel. In the morning I usually drink a cup of coffee, read the news and walk to the university, where my friends are waiting for me. There is nothing more interesting than learning how computers can understand the sentences that we write every day. Whatever you decide to do tomorrow, remember that it is always better to ask questions than to pretend that you know the answer. They have been living in this little town for many years and they still love the old church by the river.` },
  { id: 'hu', name: 'Hungarian', flag: '🇭🇺', text: `A gyerekek a kertben játszottak, miközben a szüleik az időjárásról beszélgettek a teraszon. Sokan azt mondják, hogy a nyelv az emberiség legfontosabb találmánya, mert a szavak segítségével meg tudjuk osztani, amit gondolunk, amit tudunk és amit érzünk. Reggel általában iszom egy csésze kávét, elolvasom a híreket, és gyalog megyek az egyetemre, ahol a barátaim már várnak rám. Nincs semmi érdekesebb annál, mint megtanulni, hogyan értik meg a számítógépek azokat a mondatokat, amelyeket mindennap leírunk. Bármit is döntesz holnap, ne felejtsd el, hogy mindig jobb kérdezni, mint úgy tenni, mintha tudnád a választ. A város szélén egy öreg templom áll, és a tornyából gyönyörű kilátás nyílik a folyóra.` },
  { id: 'fr', name: 'French', flag: '🇫🇷', text: `Les enfants jouaient dans le jardin pendant que leurs parents parlaient du temps qu'il faisait sur la terrasse. Beaucoup de gens disent que la langue est la plus importante invention de l'humanité, parce qu'avec les mots nous pouvons partager ce que nous pensons, ce que nous savons et ce que nous ressentons. Le matin, je bois généralement une tasse de café, je lis les nouvelles et je vais à pied à l'université, où mes amis m'attendent. Il n'y a rien de plus intéressant que d'apprendre comment les ordinateurs peuvent comprendre les phrases que nous écrivons tous les jours. Quoi que vous décidiez de faire demain, n'oubliez pas qu'il vaut toujours mieux poser des questions que de prétendre connaître la réponse.` },
  { id: 'de', name: 'German', flag: '🇩🇪', text: `Die Kinder spielten im Garten, während ihre Eltern auf der Terrasse über das Wetter sprachen. Viele Menschen sagen, dass die Sprache die wichtigste Erfindung der Menschheit ist, weil wir mit Wörtern teilen können, was wir denken, was wir wissen und was wir fühlen. Am Morgen trinke ich gewöhnlich eine Tasse Kaffee, lese die Nachrichten und gehe zu Fuß zur Universität, wo meine Freunde auf mich warten. Es gibt nichts Interessanteres, als zu lernen, wie Computer die Sätze verstehen können, die wir jeden Tag schreiben. Was du morgen auch entscheidest, denk daran, dass es immer besser ist, Fragen zu stellen, als so zu tun, als ob man die Antwort wüsste.` },
  { id: 'es', name: 'Spanish', flag: '🇪🇸', text: `Los niños jugaban en el jardín mientras sus padres hablaban del tiempo en la terraza. Mucha gente dice que el lenguaje es el invento más importante de la humanidad, porque con las palabras podemos compartir lo que pensamos, lo que sabemos y lo que sentimos. Por la mañana suelo beber una taza de café, leer las noticias y caminar hasta la universidad, donde mis amigos me están esperando. No hay nada más interesante que aprender cómo los ordenadores pueden entender las frases que escribimos todos los días. Decidas lo que decidas mañana, recuerda que siempre es mejor hacer preguntas que fingir que conoces la respuesta.` },
  { id: 'pt', name: 'Portuguese', flag: '🇵🇹', text: `As crianças brincavam no jardim enquanto os pais conversavam sobre o tempo no terraço. Muitas pessoas dizem que a linguagem é a invenção mais importante da humanidade, porque com as palavras podemos partilhar o que pensamos, o que sabemos e o que sentimos. De manhã costumo beber uma chávena de café, ler as notícias e ir a pé até à universidade, onde os meus amigos estão à minha espera. Não há nada mais interessante do que aprender como os computadores conseguem compreender as frases que escrevemos todos os dias. Seja o que for que decidas amanhã, lembra-te de que é sempre melhor fazer perguntas do que fingir que se conhece a resposta.` },
  { id: 'it', name: 'Italian', flag: '🇮🇹', text: `I bambini giocavano in giardino mentre i genitori parlavano del tempo sulla terrazza. Molte persone dicono che il linguaggio è la più importante invenzione dell'umanità, perché con le parole possiamo condividere ciò che pensiamo, ciò che sappiamo e ciò che sentiamo. La mattina di solito bevo una tazza di caffè, leggo le notizie e vado a piedi all'università, dove i miei amici mi aspettano. Non c'è niente di più interessante che imparare come i computer possono capire le frasi che scriviamo ogni giorno. Qualunque cosa tu decida domani, ricorda che è sempre meglio fare domande che fingere di conoscere la risposta.` },
  { id: 'nl', name: 'Dutch', flag: '🇳🇱', text: `De kinderen speelden in de tuin terwijl hun ouders op het terras over het weer praatten. Veel mensen zeggen dat taal de belangrijkste uitvinding van de mensheid is, omdat we met woorden kunnen delen wat we denken, wat we weten en wat we voelen. 's Ochtends drink ik meestal een kopje koffie, lees ik het nieuws en loop ik naar de universiteit, waar mijn vrienden op mij wachten. Er is niets interessanter dan leren hoe computers de zinnen kunnen begrijpen die wij elke dag schrijven. Wat je morgen ook besluit, onthoud dat het altijd beter is om vragen te stellen dan te doen alsof je het antwoord weet.` },
  { id: 'cs', name: 'Czech', flag: '🇨🇿', text: `Děti si hrály na zahradě, zatímco jejich rodiče na terase mluvili o počasí. Mnoho lidí říká, že jazyk je nejdůležitější vynález lidstva, protože pomocí slov můžeme sdílet to, co si myslíme, co víme a co cítíme. Ráno obvykle piji šálek kávy, čtu zprávy a jdu pěšky na univerzitu, kde na mě čekají moji přátelé. Není nic zajímavějšího než se naučit, jak počítače dokážou porozumět větám, které píšeme každý den. Ať se zítra rozhodneš jakkoli, pamatuj, že je vždycky lepší se ptát, než předstírat, že znáš odpověď.` },
  { id: 'tr', name: 'Turkish', flag: '🇹🇷', text: `Çocuklar bahçede oynarken anne babaları terasta hava durumu hakkında konuşuyordu. Birçok insan, dilin insanlığın en önemli icadı olduğunu söyler, çünkü kelimelerle düşündüklerimizi, bildiklerimizi ve hissettiklerimizi paylaşabiliriz. Sabahları genellikle bir fincan kahve içer, haberleri okur ve arkadaşlarımın beni beklediği üniversiteye yürürüm. Bilgisayarların her gün yazdığımız cümleleri nasıl anlayabildiğini öğrenmekten daha ilginç bir şey yoktur. Yarın ne karar verirsen ver, cevabı biliyormuş gibi davranmaktansa soru sormanın her zaman daha iyi olduğunu unutma.` },
  { id: 'la', name: 'Latin', flag: '🏛️', text: `Pueri in horto ludebant, dum parentes eorum de tempestate in solario loquebantur. Multi homines dicunt linguam esse maximam inventionem generis humani, quia verbis communicare possumus quae cogitamus, quae scimus et quae sentimus. Mane plerumque poculum aquae bibo, nuntios lego et ad universitatem pedibus eo, ubi amici mei me exspectant. Nihil est iucundius quam discere quomodo machinae sententias quas cotidie scribimus intellegere possint. Quidquid cras decreveris, memento semper melius esse quaerere quam simulare te responsum scire. Omnium hominum natura est ut ad sapientiam et ad virtutem pergant, et populus Romanus senatusque in foro conveniebant, quod multae res in re publica gerendae erant.` },
]

/** First sentence of the Universal Declaration of Human Rights, as shown on the lecture slide (truncated there). */
export const MYSTERY_LANGS = [
  { id: 'hu', text: 'Tekintettel arra, hogy az emberiség családja minden egyes tagja méltóságának' },
  { id: 'en', text: 'Whereas recognition of the inherent dignity and of the equal and inalienable' },
  { id: 'fr', text: 'Considérant que la reconnaissance de la dignité inhérente à tous les membres' },
  { id: 'de', text: 'Da die Anerkennung der angeborenen Würde und der gleichen und' },
  { id: 'cs', text: 'U vědomí toho, že uznání přirozené důstojnosti a rovných a nezcizitelných práv' },
  { id: 'es', text: 'Considerando que la libertad, la justicia y la paz en el mundo tienen por base el' },
  { id: 'nl', text: 'Overwegende, dat erkenning van de inherente waardigheid en van de gelijke en' },
  { id: 'la', text: 'Omnium humanae gentis partium perspecto et cognito consensum fidemque' },
  { id: 'tr', text: 'İnsanlık ailesinin bütün üyelerinde bulunan haysiyetin ve bunların eşit ve devir' },
  { id: 'lt', text: 'Atsižvelgdama į tai, kad visiems žmonių giminės nariams būdingo orumo ir lygių' },
]

export const LANG_NAMES = Object.fromEntries([...LANGS.map((l) => [l.id, l.name]), ['lt', 'Lithuanian']])

export const LANG_PRESETS = [
  ['Hotel', 'one word, many languages'],
  ['Taxi', 'international'],
  ['Hello, how are you today?', 'easy English'],
  ['I love Paris, c\'est magnifique!', 'code switching'],
  ['Hola, how are you today?', 'code switching'],
  ['Esta é uma frase muito simples.', 'es vs pt'],
  ['Il tempo è molto bello oggi.', 'Italian'],
  ['asdfghjkl', 'keyboard mash'],
]

/* ------------------------------------------------------------------ collocation corpus (synthetic news) */
export function mulberry32(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const SUBJECTS = ['officials', 'analysts', 'researchers', 'critics', 'voters', 'engineers', 'teachers', 'farmers', 'students', 'investors', 'scientists', 'residents', 'doctors', 'reporters']
const VERBS = ['said', 'announced', 'expected', 'denied', 'reported', 'confirmed', 'warned', 'argued', 'noted', 'claimed', 'hoped', 'believed']
const ADJ = ['big', 'small', 'old', 'bright', 'sudden', 'careful', 'public', 'local', 'strong', 'quiet', 'recent', 'major', 'weak', 'early']
const NOUNS = ['plan', 'budget', 'bridge', 'report', 'storm', 'harvest', 'school', 'factory', 'election', 'proposal', 'garden', 'museum', 'river', 'tunnel', 'festival', 'contract', 'decision', 'project', 'law', 'road', 'market', 'team', 'court', 'island', 'village', 'engine']
const PREPS = ['of', 'in', 'near', 'for', 'after', 'during']
// [first, second, weight]: strong collocations with very different frequencies.
export const COLLOCATIONS = [
  ['new', 'york', 14], ['united', 'states', 12], ['prime', 'minister', 10], ['machine', 'learning', 8], ['stock', 'market', 7],
  ['climate', 'change', 7], ['white', 'house', 6], ['hong', 'kong', 4], ['san', 'francisco', 4], ['vice', 'president', 3], ['ice', 'cream', 2], ['kuala', 'lumpur', 1], ['cottage', 'cheese', 1],
]

/** Deterministic synthetic news-like corpus with known collocations, many function words and the "Mohamed Lee" trap. */
export function newsCorpus(sentences = 420, seed = 11) {
  const rng = mulberry32(seed)
  const pick = (arr) => arr[Math.floor(rng() * arr.length)]
  const coll = []
  for (const [a, b, w] of COLLOCATIONS) for (let i = 0; i < w; i++) coll.push([a, b])
  const np = () => {
    const r = rng()
    if (r < 0.19) return [...pick(coll)]
    if (r < 0.26) return ['mohamed']
    if (r < 0.33) return ['lee']
    if (r < 0.36) return ['new', pick(NOUNS)]
    if (r < 0.39) return [pick(ADJ), 'york']
    if (r < 0.7) return ['the', pick(ADJ), pick(NOUNS)]
    return ['the', pick(NOUNS)]
  }
  const out = []
  for (let i = 0; i < sentences; i++) {
    const s = [pick(SUBJECTS), pick(VERBS), 'that', ...np(), 'is', 'a', pick(ADJ), pick(NOUNS), pick(PREPS), ...np()]
    if (rng() < 0.4) s.push('and', 'the', pick(NOUNS), 'was', pick(['late', 'ready', 'closed', 'open']))
    out.push(s.join(' ') + '.')
  }
  return out.join(' ')
}
