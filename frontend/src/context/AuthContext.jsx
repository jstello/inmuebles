import { createContext, useContext, useEffect, useState } from 'react';
import { auth, googleProvider } from '../firebase';
import {
    signInWithPopup,
    signOut,
    onAuthStateChanged
} from 'firebase/auth';

const AuthContext = createContext();

export function useAuth() {
    return useContext(AuthContext);
}

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        const unsubscribe = onAuthStateChanged(auth, (user) => {
            setUser(user);
            setLoading(false);
        });

        return unsubscribe;
    }, []);

    const signInWithGoogle = async () => {
        try {
            setError(null);
            const result = await signInWithPopup(auth, googleProvider);
            console.log('Sign in successful:', result.user.email);
        } catch (error) {
            console.error('Error signing in with Google:', error);
            console.error('Error code:', error.code);
            console.error('Error message:', error.message);

            // Set user-friendly error message
            if (error.code === 'auth/popup-closed-by-user') {
                setError('Popup was closed. Please try again.');
            } else if (error.code === 'auth/popup-blocked') {
                setError('Popup was blocked. Please allow popups for this site.');
            } else if (error.code === 'auth/unauthorized-domain') {
                setError('This domain is not authorized. Add localhost to Firebase Auth authorized domains.');
            } else {
                setError(error.message);
            }
        }
    };

    const logout = async () => {
        try {
            await signOut(auth);
        } catch (error) {
            console.error('Error signing out:', error);
        }
    };

    const value = {
        user,
        loading,
        error,
        signInWithGoogle,
        logout,
        isAdmin: user?.email?.endsWith('@gmail.com') // Customize admin logic
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children}
        </AuthContext.Provider>
    );
}

