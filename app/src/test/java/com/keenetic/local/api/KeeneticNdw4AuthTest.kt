package com.keenetic.local.api

import org.junit.Assert.*
import org.junit.Test

class KeeneticNdw4AuthTest {
    private fun hex(b: ByteArray) = b.joinToString("") { "%02x".format(it) }

    @Test fun argon2id_vectors() {
        fun d(p: String, s: String, t: Int, m: Int, h: Int) =
            hex(Argon2id.derive(p.toByteArray(), s.toByteArray(), t, m, 1, h))
        assertEquals("5bc693e48877bb280eda143ac6100dbc989785c9e6ec1ed616baa8d5c062ca217213e5bfddcef0fc789c02c1efccab82400195dd9e8cf3e28cc68877ed5d2302",
            d("password","somesalt",2,8,64))
        assertEquals("058202c0723cd88c24408ccac1cbf828dee63bcf3843a150ea364a1e0b4e1ff8",
            d("password","somesalt",2,16,32))
        assertEquals("f137f8e186a403a679ccd0606e5ab5dcdafe43c1640855ac8c6e33e9bd63eeb3",
            d("password","somesalt",1,8,32))
        assertEquals("e15da965956d8bc964686da11e64b969948a5ade459ccf87759ab6f7d96609e7",
            d("test","0123456789abcdef",3,32,32))
    }

}
