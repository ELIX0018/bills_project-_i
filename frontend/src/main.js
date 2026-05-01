import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { setupApiInterceptors } from './services/api'
import { useUserStore } from './stores/user'
import { 
  Button, 
  Form, 
  Field, 
  Toast, 
  Tabbar, 
  TabbarItem, 
  Popup, 
  Picker,
  Cell,
  CellGroup,
  NavBar,
  Dialog,
  NumberKeyboard,
  Calendar,
  Switch,
  Tag,
  List,
  PullRefresh,
  ActionSheet,
  Divider,
  Empty,
  Loading,
  Icon,
  SwipeCell,
  Uploader,
  NoticeBar
} from 'vant'
import 'vant/lib/index.css'
import './styles/index.less'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

const userStore = useUserStore()
setupApiInterceptors(userStore)

app.use(Button)
app.use(Form)
app.use(Field)
app.use(Toast)
app.use(Tabbar)
app.use(TabbarItem)
app.use(Popup)
app.use(Picker)
app.use(Cell)
app.use(CellGroup)
app.use(NavBar)
app.use(Dialog)
app.use(NumberKeyboard)
app.use(Calendar)
app.use(Switch)
app.use(Tag)
app.use(List)
app.use(PullRefresh)
app.use(ActionSheet)
app.use(Divider)
app.use(Empty)
app.use(Loading)
app.use(Icon)
app.use(SwipeCell)
app.use(Uploader)
app.use(NoticeBar)

app.mount('#app')
