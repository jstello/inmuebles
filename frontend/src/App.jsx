import { useState, useEffect } from 'react'
import { useAuth } from './context/AuthContext'
import PropertyCards from './components/PropertyCards'
import Calendar from './components/Calendar'
import ChatWidget from './components/ChatWidget'
import AuthButton from './components/AuthButton'
import { apiJson } from './api'

function LoginScreen() {
    const { error } = useAuth()

    return (
        <div className="login-screen">
            <div className="login-card glass">
                <h1>🏠 Inmuebles</h1>
                <p>Calendario de disponibilidad de propiedades</p>
                <div className="login-message">
                    <p>Inicia sesión para ver las reservaciones</p>
                </div>
                {error && (
                    <div className="login-error">
                        <p>⚠️ {error}</p>
                    </div>
                )}
                <AuthButton />
            </div>
        </div>
    )
}

function App() {
    const { user, loading: authLoading } = useAuth()
    const [selectedDate, setSelectedDate] = useState(() => {
        const today = new Date()
        return today.toISOString().split('T')[0]
    })
    const [availability, setAvailability] = useState(null)
    const [reservations, setReservations] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        if (user) {
            fetchData()
        }
    }, [selectedDate, user])

    const fetchData = async () => {
        setLoading(true)
        setError(null)

        try {
            const [availData, resvData] = await Promise.all([
                apiJson(user, `/api/availability?target_date=${selectedDate}`),
                apiJson(user, '/api/reservations')
            ])

            setAvailability(availData)
            setReservations(resvData)
        } catch (err) {
            console.error('Error loading API data:', err)
            setError('No pudimos cargar las reservaciones. Intenta cerrar sesión e ingresar de nuevo.')
        } finally {
            setLoading(false)
        }
    }

    const formatDate = (dateStr) => {
        if (!dateStr) return ''
        const date = new Date(dateStr)
        return date.toLocaleDateString('es-CO', { day: 'numeric', month: 'short' })
    }

    // Show loading while checking auth
    if (authLoading) {
        return (
            <div className="login-screen">
                <div className="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        )
    }

    // Show login screen if not authenticated
    if (!user) {
        return <LoginScreen />
    }

    // Show dashboard if authenticated
    return (
        <div className="container">
            <header className="header">
                <div className="header-content">
                    <div>
                        <h1>🏠 Inmuebles</h1>
                        <p>Calendario de disponibilidad de propiedades</p>
                    </div>
                    <AuthButton />
                </div>
            </header>

            <div className="date-picker-wrapper">
                <input
                    type="date"
                    className="date-picker"
                    value={selectedDate}
                    onChange={(e) => setSelectedDate(e.target.value)}
                />
            </div>

            <PropertyCards
                availability={availability}
                loading={loading}
                formatDate={formatDate}
            />

            {error && <div className="error-banner">{error}</div>}

            <Calendar
                reservations={reservations}
                selectedDate={selectedDate}
            />

            <ChatWidget />
        </div>
    )
}

export default App
