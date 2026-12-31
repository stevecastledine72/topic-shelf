// Reads, checks and saves the shelf. Everything stays in this browser's local storage.

const KEY = 'topic-shelf'
export const NOTE_LIMIT = 2000

/** Returns the saved topics. Throws if the browser blocks storage or the data can't be read. */
export function read() {
  const saved = localStorage.getItem(KEY)
  if (saved === null) return []
  const { version, topics } = JSON.parse(saved)
  if (version !== 1 || !Array.isArray(topics)) throw new Error('Unknown saved data')
  return topics
}

const same = (a, b) => a.trim().toLowerCase() === b.trim().toLowerCase()

/** Returns what is wrong with each box, or an empty object. */
export function check({ url, topic, note }) {
  const wrong = {}
  if (!url.trim()) wrong.url = 'Add a link.'
  else if (!isWebAddress(url.trim())) wrong.url = 'Use a full web address, starting with http:// or https://.'
  if (!topic.trim()) wrong.topic = 'Add a topic.'
  if (!note.trim()) wrong.note = 'Add a note on what you learned.'
  else if (note.trim().length > NOTE_LIMIT) {
    wrong.note = `Shorten this to ${NOTE_LIMIT.toLocaleString('en-GB')} characters. It has ${note.trim().length.toLocaleString('en-GB')}.`
  }
  return wrong
}

function isWebAddress(text) {
  return /^https?:\/\//i.test(text) && URL.canParse(text)
}

/** Saves an entry and returns { topic, duplicate }. Throws if the browser won't save. */
export function add({ url, topic, note }) {
  // Read again each time, so entries saved in another tab are kept.
  const topics = read()
  let home = topics.find(t => same(t.name, topic))
  if (home?.entries.some(e => e.url === url.trim())) return { topic: home.name, duplicate: true }
  if (!home) topics.push(home = { name: topic.trim(), entries: [] })
  home.entries.unshift({ url: url.trim(), note: note.trim(), savedAt: new Date().toISOString() })
  localStorage.setItem(KEY, JSON.stringify({ version: 1, topics }))
  return { topic: home.name, duplicate: false }
}
