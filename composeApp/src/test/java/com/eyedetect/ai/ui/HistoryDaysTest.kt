package com.eyedetect.ai.ui

import java.util.Calendar
import org.junit.Assert.assertEquals
import org.junit.Test

/** [startOfDay] va [lastDays]: tarix ekranidagi kun filtri uchun. */
class HistoryDaysTest {
    private fun at(y: Int, m: Int, d: Int, h: Int = 0, min: Int = 0): Long =
        Calendar.getInstance().apply { clear(); set(y, m, d, h, min) }.timeInMillis

    @Test
    fun `startOfDay drops the time of day`() {
        assertEquals(at(2026, Calendar.DECEMBER, 8), startOfDay(at(2026, Calendar.DECEMBER, 8, 23, 59)))
        assertEquals(at(2026, Calendar.DECEMBER, 8), startOfDay(at(2026, Calendar.DECEMBER, 8)))
    }

    @Test
    fun `lastDays ends today and crosses the month boundary`() {
        val days = lastDays(at(2027, Calendar.JANUARY, 3, 15, 30))
        assertEquals(7, days.size)
        assertEquals(at(2026, Calendar.DECEMBER, 28), days.first())
        assertEquals(at(2027, Calendar.JANUARY, 3), days.last())
    }
}
