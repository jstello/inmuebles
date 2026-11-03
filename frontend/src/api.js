export async function apiFetch(user, input, init = {}) {
    if (!user) {
        throw new Error('Debes iniciar sesión para continuar.')
    }

    const token = await user.getIdToken()
    const headers = new Headers(init.headers || {})
    headers.set('Authorization', `Bearer ${token}`)

    const response = await fetch(input, {
        ...init,
        headers,
    })

    if (!response.ok) {
        throw new Error(`API request failed with status ${response.status}`)
    }

    return response
}

export async function apiJson(user, input, init = {}) {
    const response = await apiFetch(user, input, init)
    return response.json()
}
