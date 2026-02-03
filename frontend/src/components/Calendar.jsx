import FullCalendar from '@fullcalendar/react'
import dayGridPlugin from '@fullcalendar/daygrid'

const Calendar = ({ reservations, selectedDate }) => {
    // Transform reservations to FullCalendar event format
    const events = reservations.map((res) => ({
        id: res.id,
        title: res.title,
        start: res.start,
        end: res.end,
        backgroundColor: res.color,
        borderColor: res.color,
        textColor: '#ffffff',
    }))

    return (
        <div className="glass calendar-container">
            <h2>📅 Calendario</h2>
            <FullCalendar
                plugins={[dayGridPlugin]}
                initialView="dayGridMonth"
                initialDate={selectedDate}
                events={events}
                headerToolbar={{
                    left: 'prev,next today',
                    center: 'title',
                    right: 'dayGridMonth,dayGridWeek',
                }}
                height="auto"
                displayEventTime={false}
                eventDisplay="block"
                locale="es"
                buttonText={{
                    today: 'Hoy',
                    month: 'Mes',
                    week: 'Semana',
                }}
            />
        </div>
    )
}

export default Calendar
