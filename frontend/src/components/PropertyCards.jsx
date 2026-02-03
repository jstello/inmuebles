const PropertyCards = ({ availability, loading, formatDate }) => {
    const properties = [
        { key: 'SantaCruz', name: 'Santa Cruz', className: 'santacruz' },
        { key: 'Cartagena', name: 'Cartagena', className: 'cartagena' },
        { key: 'Miravalle', name: 'Miravalle', className: 'miravalle' },
    ]

    if (loading) {
        return (
            <div className="property-grid">
                {properties.map((prop) => (
                    <div key={prop.key} className={`glass property-card ${prop.className}`}>
                        <h3><span className="dot"></span> {prop.name}</h3>
                        <div className="status">
                            <span className="loading-dots">
                                <span></span><span></span><span></span>
                            </span>
                        </div>
                    </div>
                ))}
            </div>
        )
    }

    return (
        <div className="property-grid">
            {properties.map((prop) => {
                const data = availability?.properties?.[prop.key]
                const isAvailable = data?.status === 'available'

                return (
                    <div key={prop.key} className={`glass property-card ${prop.className}`}>
                        <h3><span className="dot"></span> {prop.name}</h3>
                        <div className={`status ${isAvailable ? 'available' : 'occupied'}`}>
                            {isAvailable ? 'Libre' : data?.tenant || '—'}
                        </div>
                        <div className="dates">
                            {isAvailable
                                ? 'Disponible ahora'
                                : `${formatDate(data?.arrival)} → ${formatDate(data?.departure)}`
                            }
                        </div>
                    </div>
                )
            })}
        </div>
    )
}

export default PropertyCards
