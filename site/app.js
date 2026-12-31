// Draws the shelf and handles the form. Text is always added as text, never as page code.
import { NOTE_LIMIT, add, check, read } from './store.js'

const $ = id => document.getElementById(id)
const form = $('form')
const boxes = { url: $('url'), topic: $('topic'), note: $('note') }
const NOT_SAVED = 'This was not saved. Your browser is blocking storage, or it is full. What you typed is still here.'
const UNREADABLE = 'Your saved links could not be read, so nothing will be changed. Your browser may be blocking storage.'
let open = null
let match = null // the link of an entry the user tried to save twice
let lastSave = -Infinity

function element(tag, text, properties = {}) {
  return Object.assign(document.createElement(tag), { textContent: text }, properties)
}

function draw() {
  let topics = []
  try {
    topics = read()
    $('problem').textContent = ''
  } catch {
    $('problem').textContent = UNREADABLE
  }
  const shown = topics.find(t => t.name === open) ?? latest(topics)
  open = shown?.name ?? null

  const focused = $('topics').contains(document.activeElement) ? document.activeElement.value : null
  $('topics').replaceChildren(...topics.map(t => {
    const button = element('button', '', { type: 'button', value: t.name, onclick: () => choose(t.name) })
    button.setAttribute('aria-pressed', t === shown)
    button.append(element('span', t.name), element('small', t.entries.length === 1 ? '1 link' : `${t.entries.length} links`))
    return button
  }))
  if (focused !== null) [...$('topics').children].find(b => b.value === focused)?.focus({ preventScroll: true })
  $('known').replaceChildren(...topics.map(t => element('option', '', { value: t.name })))
  $('shelf').hidden = !shown
  $('welcome').hidden = Boolean(shown || $('problem').textContent)
  $('name').textContent = open ?? ''
  $('entries').replaceChildren(...(shown?.entries ?? []).map(entry))
}

function choose(name) {
  open = name
  match = null
  draw()
  $('name').scrollIntoView({ block: 'nearest' })
}

function latest(topics) {
  return topics.reduce((a, b) => !a || b.entries[0].savedAt > a.entries[0].savedAt ? b : a, undefined)
}

function entry({ url, note, savedAt }) {
  const item = element('li', '')
  const day = new Date(savedAt).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
  if (url === match) {
    item.tabIndex = -1
    item.id = 'match'
    item.append(element('strong', 'Already saved'))
  }
  item.append(
    element('p', note),
    element('a', url, { href: url, target: '_blank', rel: 'noopener noreferrer' }),
    element('time', day, { dateTime: savedAt }))
  return item
}

function explain(wrong) {
  for (const [name, box] of Object.entries(boxes)) {
    $(`${name}-wrong`).textContent = wrong[name] ?? ''
    box.setAttribute('aria-invalid', name in wrong)
  }
  const first = Object.keys(boxes).find(name => name in wrong)
  if (first) boxes[first].focus()
}

function count() {
  const length = boxes.note.value.trim().length
  $('count').textContent = length < NOTE_LIMIT * 0.9 ? ''
    : `${length.toLocaleString('en-GB')} of ${NOTE_LIMIT.toLocaleString('en-GB')} characters`
}

form.addEventListener('submit', event => {
  event.preventDefault()
  // A double-click sends the form twice. The second time it has just been emptied.
  if (!boxes.url.value && !boxes.note.value && event.timeStamp - lastSave < 600) return
  $('result').textContent = ''
  const typed = { url: boxes.url.value, topic: boxes.topic.value, note: boxes.note.value }
  const wrong = check(typed)
  explain(wrong)
  if (Object.keys(wrong).length) return
  try {
    const { topic, duplicate } = add(typed)
    open = topic
    match = duplicate ? typed.url.trim() : null
    draw()
    if (duplicate) {
      explain({ url: `This link is already in ${topic}. It was not saved again.` })
      return $('match').focus()
    }
    lastSave = event.timeStamp
    $('result').textContent = `Saved to ${topic}.`
    boxes.url.value = boxes.note.value = ''
    count()
    boxes.url.focus()
  } catch {
    $('result').textContent = NOT_SAVED
  }
})
boxes.note.addEventListener('input', count)
addEventListener('storage', draw)
draw()
