package app.enhanceyt.desktop

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LinkHandlerTest {
    @Test
    fun linksBecomeYouTubeLinks() {
        val w = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assertEquals(w, LinkHandler.clean("enhanceyt://www.youtube.com/watch?v=dQw4w9WgXcQ"))
        assertEquals(w, LinkHandler.clean("enhanceyt:https://www.youtube.com/watch?v=dQw4w9WgXcQ"))
        assertEquals(w, LinkHandler.clean("enhanceyt://https//www.youtube.com/watch?v=dQw4w9WgXcQ".replace("https//", "https://")))
        assertEquals(w, LinkHandler.clean("enhanceyt://watch?v=dQw4w9WgXcQ"))
        assertEquals(w, LinkHandler.clean("enhanceyt://dQw4w9WgXcQ"))
        assertEquals("https://youtu.be/dQw4w9WgXcQ", LinkHandler.clean("\"https://youtu.be/dQw4w9WgXcQ\""))
        assertEquals("https://m.youtube.com/@chan", LinkHandler.clean("enhanceyt://m.youtube.com/@chan"))
        assertNull(LinkHandler.clean("https://example.com/watch?x=1"))
        assertNull(LinkHandler.clean("--tray"))
        assertEquals(w, LinkHandler.fromArgs(arrayOf("--tray", "enhanceyt://www.youtube.com/watch?v=dQw4w9WgXcQ")))
    }
}
