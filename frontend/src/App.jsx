import { useState, useEffect } from 'react'
import PropertyCards from './components/PropertyCards'
import Calendar from './components/Calendar'
import ChatWidget from './components/ChatWidget'

function App() {
    const [selectedDate, setSelectedDate] = useState(() => {
        const today = new Date()
        return today.toISOString().split('T')[0]
    })
    const [availability, setAvailability] = useState(null)
    const [reservations, setReservations] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetchData()
    }, [selectedDate])

    const fetchData = async () => {
        setLoading(true)

        const [availRes, resvRes] = await Promise.all([
            fetch(`/api/availability?target_date=${selectedDate}`),
            fetch('/api/reservations')
        ])

        const availData = await availRes.json()
        const resvData = await resvRes.json()

        setAvailability(availData)
        setReservations(resvData)
        setLoading(false)
    }

    const formatDate = (dateStr) => {
        if (!dateStr) return ''
        const date = new Date(dateStr)
        return date.toLocaleDateString('es-CO', { day: 'numeric', month: 'short' })
    }

    return (
        <div className="container">
            <header className="header">
                <h1>🏠 Inmuebles</h1>
                <p>Calendario de disponibilidad de propiedades</p>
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

            <Calendar
                reservations={reservations}
                selectedDate={selectedDate}
            />

            <ChatWidget />
        </div>
    )
}

export default App
