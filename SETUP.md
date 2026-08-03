# 📚 Rastreador de Clases — Guía de Configuración

## Paso 1: Crear cuenta y proyecto en Supabase

1. Ve a **https://supabase.com** → clic en **"Start your project"**
2. Regístrate con tu email o cuenta de GitHub/Google
3. Una vez dentro, clic en **"New Project"**
4. Rellena:
   - **Name**: `rastreador-clases` (o cualquier nombre)
   - **Database Password**: anota esta contraseña en un lugar seguro
   - **Region**: elige la más cercana a ti (ej. East US o South America)
5. Espera ~2 minutos mientras Supabase configura todo

---

## Paso 2: Crear la tabla en la base de datos

1. En tu proyecto de Supabase, ve al menú lateral → **"SQL Editor"**
2. Clic en **"New Query"**
3. Copia todo el contenido del archivo **`supabase-setup.sql`** y pégalo en el editor
4. Clic en **"Run"** (botón verde)
5. Verás un mensaje de éxito ✅

---

## Paso 3: Obtener las credenciales

1. En el menú lateral de Supabase → **"Project Settings"** (ícono de engranaje)
2. Clic en **"API"**
3. Copia estos dos valores:

   - **Project URL** → algo como `https://abcdefghijk.supabase.co`
   - **anon / public key** → una cadena larga que empieza con `eyJhbGci...`

---

## Paso 4: Configurar la app

1. Abre el archivo **`index.html`** en un editor de texto (Notepad, VS Code, etc.)
2. Busca estas dos líneas cerca del inicio del archivo `app.js`:

   ```javascript
   const SUPABASE_URL = 'TU_URL_AQUI';
   const SUPABASE_ANON_KEY = 'TU_ANON_KEY_AQUI';
   ```

3. Reemplaza `TU_URL_AQUI` y `TU_ANON_KEY_AQUI` con los valores que copiaste

---

## Paso 5: Usar la app

1. Abre **`index.html`** directamente en tu navegador (doble clic en el archivo)
2. ¡Listo! 🎉

---

## ❓ Preguntas frecuentes

**¿Se borran los datos?**
No. Los datos se guardan en Supabase y persisten permanentemente.

**¿Cómo funciona el historial por mes?**
Cada sesión se guarda con el mes y año. El 1ro de cada mes comienza un nuevo período automáticamente — no hay reinicio manual.

**¿Puedo ver el historial desde otro dispositivo?**
Sí, los datos están en la nube. Solo necesitas el mismo archivo `index.html` con las mismas credenciales.
