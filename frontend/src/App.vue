<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'

const DJANGO_API = 'http://127.0.0.1:8000/api'
const RASA_API = 'http://localhost:5005/webhooks/rest/webhook'

const messagesContainer = ref(null)
const messages = ref([
  { sender: 'bot', text: 'Cześć. Pomogę Ci uporządkować zadania i utrzymać skupienie.' }
])

const userMessage = ref('')
const selectedStyle = ref('nieformalny')

const tasks = ref([])
const reminders = ref([])

const showTaskModal = ref(false)
const showReminderModal = ref(false)
const activeReminder = ref(null)

const newTask = ref({
  title: '',
  priority: 'średni',
  status: 'do_zrobienia'
})

const newReminder = ref({
  name: '',
  reminder_datetime: ''
})

const deleteModal = ref({
  visible: false,
  type: null,
  item: null
})

const focusActive = ref(false)
const focusDuration = ref(0)
const remainingSeconds = ref(0)
const timerId = ref(null)
const reminderIntervalId = ref(null)

const formattedTime = computed(() => {
  const minutes = Math.floor(remainingSeconds.value / 60)
  const seconds = remainingSeconds.value % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})

const focusProgress = computed(() => {
  if (!focusDuration.value) return 0
  const totalSeconds = focusDuration.value * 60
  return Math.round(((totalSeconds - remainingSeconds.value) / totalSeconds) * 100)
})

function formatStatus(status) {
  if (status === 'do_zrobienia') return 'do zrobienia'
  if (status === 'w_trakcie') return 'w trakcie'
  if (status === 'zrobione') return 'zrobione'
  return status
}

function formatDateTime(dateTime) {
  return new Date(dateTime).toLocaleString('pl-PL')
}

function scrollChatToBottom() {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

function addMessage(sender, text) {
  messages.value.push({ sender, text })
  scrollChatToBottom()
}

async function loadTasks() {
  const response = await fetch(`${DJANGO_API}/tasks/`)
  tasks.value = await response.json()
}

async function loadReminders() {
  const response = await fetch(`${DJANGO_API}/reminders/`)
  reminders.value = await response.json()
}

async function createTask() {
  if (!newTask.value.title.trim()) return

  await fetch(`${DJANGO_API}/tasks/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(newTask.value)
  })

  showTaskModal.value = false
  newTask.value = { title: '', priority: 'średni', status: 'do_zrobienia' }

  await loadTasks()
  addMessage('bot', 'Zadanie zostało dodane do listy.')
}

async function createReminder() {
  if (!newReminder.value.name.trim() || !newReminder.value.reminder_datetime) return

  await fetch(`${DJANGO_API}/reminders/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name: newReminder.value.name,
      reminder_datetime: new Date(newReminder.value.reminder_datetime).toISOString(),
      is_triggered: false
    })
  })

  showReminderModal.value = false
  newReminder.value = { name: '', reminder_datetime: '' }

  await loadReminders()
  addMessage('bot', 'Przypomnienie zostało dodane.')
}

async function markTaskDone(taskId) {
  await fetch(`${DJANGO_API}/tasks/${taskId}/done/`, { method: 'PATCH' })
  await loadTasks()
  addMessage('bot', 'Zadanie zostało oznaczone jako zrobione.')
}

async function deleteReminder(reminderId) {
  await fetch(`${DJANGO_API}/reminders/${reminderId}/`, { method: 'DELETE' })
  await loadReminders()
}

function speakReminder(title) {
  if (!window.speechSynthesis) return

  const text = `Przypomnienie: ${title}`
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'pl-PL'
  window.speechSynthesis.speak(utterance)
}

async function checkReminders() {
  const now = new Date()

  for (const reminder of reminders.value) {
    const reminderTime = new Date(reminder.reminder_datetime)

    if (!reminder.is_triggered && reminderTime <= now) {
      activeReminder.value = reminder
      speakReminder(reminder.name)
      await deleteReminder(reminder.id)
      break
    }
  }
}

function closeReminderModal() {
  activeReminder.value = null
}

function openTaskModal() {
  showTaskModal.value = true
}

function openReminderModal() {
  showReminderModal.value = true
}

function startFocusTimer(minutes) {
  stopFocusTimer(false)

  focusActive.value = true
  focusDuration.value = minutes
  remainingSeconds.value = minutes * 60

  timerId.value = setInterval(() => {
    if (remainingSeconds.value > 0) {
      remainingSeconds.value--
    } else {
      stopFocusTimer(false)
      addMessage('bot', 'Sesja skupienia została zakończona. Dobra robota.')
    }
  }, 1000)
}

function stopFocusTimer(addStopMessage = true) {
  if (timerId.value) {
    clearInterval(timerId.value)
    timerId.value = null
  }

  focusActive.value = false
  focusDuration.value = 0
  remainingSeconds.value = 0

  if (addStopMessage) {
    addMessage('bot', 'Tryb skupienia został zatrzymany.')
  }
}

function askForFocusDuration() {
  addMessage('user', 'rozpocznij tryb skupienia')
  addMessage('bot', 'Na ile minut chcesz ustawić tryb skupienia? Wybierz 5, 10, 15 albo 25 minut.')
}

function shouldUseRasa(text) {
  const message = text.toLowerCase()

  const rasaKeywords = [
    // focus mode start
    'włącz tryb skupienia',
    'uruchom tryb skupienia',
    'rozpocznij tryb skupienia',
    'rozpocznij skupienie',
    'chcę się skupić',
    'chcę włączyć tryb skupienia',
    'chcę tryb skupienia',
    'tryb skupienia',
    'focus mode',
    'start focus',
    'rozpocznij focus',

    // focus mode stop
    'zatrzymaj tryb skupienia',
    'wyłącz tryb skupienia',
    'zatrzymaj skupienie',
    'stop focus',
    'koniec skupienia',
    'przerwij skupienie',
    'chcę zatrzymać tryb skupienia',

    // style
    'ustaw styl formalny',
    'ustaw styl nieformalny',
    'styl formalny',
    'styl nieformalny',

    // help
    'pomoc',
    'co możesz zrobić?',
    'jakie masz funkcje?',
    'co mogę zrobić?',

    // greetings
    'hej',
    'cześć',
    'dzień dobry',
    'dobry wieczór',
    'pa',
    'do widzenia',
    'witam',
    'witaj'

  ]

  const durationPattern =
    /^(5|10|15|20|25|30)( minut|minuty|min)?$/i

  return (
    rasaKeywords.some(keyword => message.includes(keyword)) ||
    durationPattern.test(message.trim())
  )
}

async function sendMessage() {
  const text = userMessage.value.trim()

  if (!text) return

  if (focusActive.value && text !== 'zatrzymaj tryb skupienia') {
    return
  }

  addMessage('user', text)
  userMessage.value = ''

  const normalizedText = text.toLowerCase()

  if (normalizedText.includes('dodaj zadanie')) {
    openTaskModal()
    addMessage('bot', 'Otwieram formularz dodawania zadania.')
    return
  }

  if (
    normalizedText.includes('ustaw przypomnienie') ||
    normalizedText.includes('dodaj przypomnienie')
  ) {
    openReminderModal()
    addMessage('bot', 'Otwieram formularz dodawania przypomnienia.')
    return
  }

  try {
    if (!shouldUseRasa(text)) {
      await sendToAiFallback(text)
      return
    }

    const response = await fetch(RASA_API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender: 'user', message: text })
    })

    const botResponses = await response.json()

    if (!botResponses.length) {
      await sendToAiFallback(text)
      return
    }

    botResponses.forEach((response) => {
      if (response.text) addMessage('bot', response.text)

      if (response.custom?.type === 'focus_started') {
        startFocusTimer(response.custom.duration)
      }

      if (response.custom?.type === 'focus_stopped') {
        stopFocusTimer(false)
      }
    })
  } catch (error) {
    await sendToAiFallback(text)
  }
}

function openDeleteModal(type, item) {
  deleteModal.value = {
    visible: true,
    type,
    item
  }
}

function closeDeleteModal() {
  deleteModal.value = {
    visible: false,
    type: null,
    item: null
  }
}

async function confirmDelete() {
  const { type, item } = deleteModal.value

  if (!type || !item) return

  if (type === 'task') {
    await fetch(`${DJANGO_API}/tasks/${item.id}/`, {
      method: 'DELETE'
    })

    await loadTasks()
    addMessage('bot', 'Zadanie zostało usunięte.')
  }

  if (type === 'reminder') {
    await fetch(`${DJANGO_API}/reminders/${item.id}/`, {
      method: 'DELETE'
    })

    await loadReminders()
    addMessage('bot', 'Przypomnienie zostało usunięte.')
  }

  closeDeleteModal()
}

function sendQuickMessage(text) {
  if (text === 'dodaj zadanie') {
    openTaskModal()
    return
  }

  if (text === 'ustaw przypomnienie') {
    openReminderModal()
    return
  }

  userMessage.value = text
  sendMessage()
}

async function sendToAiFallback(text) {
  try {
    const response = await fetch(`${DJANGO_API}/ai-fallback/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        style: selectedStyle.value
      })
    })

    const data = await response.json()
    addMessage('bot', data.answer)
  } catch (error) {
    addMessage('bot', 'Nie udało się połączyć z modułem AI.')
  }
}

onMounted(async () => {
  await loadTasks()
  await loadReminders()

  reminderIntervalId.value = setInterval(async () => {
    await loadReminders()
    await checkReminders()
  }, 1000)
})

onUnmounted(() => {
  if (timerId.value) clearInterval(timerId.value)
  if (reminderIntervalId.value) clearInterval(reminderIntervalId.value)
})
</script>

<template>
  <main class="app-shell">
    <section class="left-panel panel">
      <div class="section-header">
        <h2>Zadania</h2>
      </div>

      <div class="task-list">
        <article
          v-for="task in tasks"
          :key="task.id"
          class="task-card"
          :class="{ done: task.status === 'zrobione' }"
        >
          <h3>{{ task.title }}</h3>
          <p>Status: {{ formatStatus(task.status) }}</p>
          <span class="priority">{{ task.priority }}</span>

          <button
            v-if="task.status !== 'zrobione'"
            class="small-button"
            @click="markTaskDone(task.id)"
          >
            Zrobione
          </button>

          <button
            class="delete-button"
            @click="openDeleteModal('task', task)"
          >
            Usuń
          </button>
        </article>
      </div>

      <button class="secondary-button" @click="openTaskModal">
        Dodaj zadanie
      </button>

      <div class="section-header reminders-header">
        <h2>Przypomnienia</h2>
      </div>

      <div class="reminder-list">
        <article
          v-for="reminder in reminders"
          :key="reminder.id"
          class="reminder-card"
        >
          <h3>{{ reminder.name }}</h3>
          <p>{{ formatDateTime(reminder.reminder_datetime) }}</p>

          <button
            class="delete-button"
            @click="openDeleteModal('reminder', reminder)"
          >
            Usuń
          </button>
        </article>

        <p v-if="!reminders.length" class="empty-text">
          Brak przypomnień.
        </p>
      </div>

      <button class="secondary-button" @click="openReminderModal">
        Dodaj przypomnienie
      </button>
    </section>

    <section class="chat-panel panel">
      <div class="section-header">
        <h1>Asystent skupienia - chat</h1>
        <p class="description">
          Krótkie komunikaty, proste decyzje i prowadzenie krok po kroku.
        </p>
      </div>

      <div class="style-row">
        <span>Styl odpowiedzi:</span>

        <button
          :class="{ active: selectedStyle === 'formalny' }"
          @click="selectedStyle = 'formalny'; sendQuickMessage('ustaw styl formalny')"
        >
          Formalny
        </button>

        <button
          :class="{ active: selectedStyle === 'nieformalny' }"
          @click="selectedStyle = 'nieformalny'; sendQuickMessage('ustaw styl nieformalny')"
        >
          Nieformalny
        </button>

        <button @click="sendQuickMessage('co możesz zrobić')">
          Pomoc
        </button>
      </div>

      <div class="messages" ref="messagesContainer">
        <div
          v-for="(message, index) in messages"
          :key="index"
          class="message"
          :class="message.sender"
        >
          {{ message.text }}
        </div>
      </div>

      <form class="chat-input" @submit.prevent="sendMessage">
        <input
          v-model="userMessage"
          type="text"
          :disabled="focusActive"
          :placeholder="focusActive ? 'Tryb skupienia aktywny — wpisywanie zablokowane' : 'Napisz wiadomość...'"
        />
        <button type="submit" :disabled="focusActive">Wyślij</button>
      </form>
    </section>

    <section class="right-panel panel">
      <div class="section-header">
        <h2>Tryb skupienia</h2>
      </div>

      <div class="timer-card" :class="{ active: focusActive }">
        <p class="timer-label">
          {{ focusActive ? 'Sesja trwa' : 'Brak aktywnej sesji' }}
        </p>

        <div class="timer">
          {{ focusActive ? formattedTime : '00:00' }}
        </div>

        <div class="progress-bar">
          <div class="progress" :style="{ width: `${focusProgress}%` }"></div>
        </div>

        <p class="progress-text">Postęp: {{ focusProgress }}%</p>

        <button
          v-if="focusActive"
          class="stop-button"
          @click="sendQuickMessage('zatrzymaj tryb skupienia')"
        >
          Zatrzymaj skupienie
        </button>

        <div v-else class="duration-buttons">
          <button @click="sendQuickMessage('rozpocznij skupienie na 5 minut')">5 min</button>
          <button @click="sendQuickMessage('rozpocznij skupienie na 10 minut')">10 min</button>
          <button @click="sendQuickMessage('rozpocznij skupienie na 15 minut')">15 min</button>
          <button @click="sendQuickMessage('rozpocznij skupienie na 25 minut')">25 min</button>
        </div>
      </div>

      <div class="focus-note">
        Podczas trybu skupienia pole wpisywania jest zablokowane, żeby ograniczyć rozpraszanie.
      </div>
    </section>

    <div v-if="showTaskModal" class="modal-backdrop">
      <div class="modal">
        <h2>Dodaj zadanie</h2>

        <label>
          Nazwa zadania
          <input v-model="newTask.title" type="text" required />
        </label>

        <label>
          Priorytet
          <select v-model="newTask.priority">
            <option>niski</option>
            <option>średni</option>
            <option>wysoki</option>
          </select>
        </label>

        <label>
          Stan zadania
          <select v-model="newTask.status">
            <option value="do_zrobienia">do zrobienia</option>
            <option value="w_trakcie">w trakcie</option>
            <option value="zrobione">zrobione</option>
          </select>
        </label>

        <div class="modal-actions">
          <button class="cancel-button" @click="showTaskModal = false">Anuluj</button>
          <button class="confirm-button" @click="createTask">Dodaj</button>
        </div>
      </div>
    </div>

    <div v-if="showReminderModal" class="modal-backdrop">
      <div class="modal">
        <h2>Dodaj przypomnienie</h2>

        <label>
          Nazwa przypomnienia
          <input v-model="newReminder.name" type="text" required />
        </label>

        <label>
          Data i godzina
          <input v-model="newReminder.reminder_datetime" type="datetime-local" required />
        </label>

        <div class="modal-actions">
          <button class="cancel-button" @click="showReminderModal = false">Anuluj</button>
          <button class="confirm-button" @click="createReminder">Dodaj</button>
        </div>
      </div>
    </div>

    <div v-if="activeReminder" class="modal-backdrop">
      <div class="modal reminder-alert">
        <h2>Przypomnienie</h2>
        <p>{{ activeReminder.name }}</p>

        <div class="modal-actions">
          <button class="confirm-button" @click="closeReminderModal">Zamknij</button>
        </div>
      </div>
    </div>

    <div v-if="deleteModal.visible" class="modal-backdrop">
      <div class="modal">
        <h2>Potwierdzenie usunięcia</h2>

        <p>
          Czy na pewno chcesz usunąć
          {{ deleteModal.type === 'task' ? 'zadanie' : 'przypomnienie' }}
          „{{ deleteModal.item?.title || deleteModal.item?.name }}”?
        </p>

        <div class="modal-actions">
          <button
            class="cancel-button"
            @click="closeDeleteModal"
          >
            Anuluj
          </button>

          <button
            class="danger-button"
            @click="confirmDelete"
          >
            Usuń
          </button>
        </div>
      </div>
    </div>
  </main>
</template>