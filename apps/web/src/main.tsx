import {StrictMode} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
function App(){return <main><h1>AXIOM</h1><p>Video knowledge, down to the second.</p><p>The cloud API is under development.</p></main>}
createRoot(document.getElementById('root')!).render(<StrictMode><App/></StrictMode>)
