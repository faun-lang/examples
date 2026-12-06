// SHA-256 of standard input, as FIPS 180-4 gives it, read in pieces.
package main

import (
	"encoding/binary"
	"fmt"
	"io"
	"log"
	"math/bits"
	"os"
)

var k = [64]uint32{
	0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
	0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
	0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
	0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
	0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
	0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
	0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
	0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
}

type state [8]uint32

var initial = state{
	0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
}

func rotateRight(x uint32, n int) uint32 {
	return bits.RotateLeft32(x, -n)
}

// compress mixes one 64-byte block into the state.
func (s *state) compress(block []byte) {
	var w [64]uint32
	for t := range 16 {
		w[t] = binary.BigEndian.Uint32(block[4*t:])
	}
	for t := 16; t < 64; t++ {
		s0 := rotateRight(w[t-15], 7) ^ rotateRight(w[t-15], 18) ^ w[t-15]>>3
		s1 := rotateRight(w[t-2], 17) ^ rotateRight(w[t-2], 19) ^ w[t-2]>>10
		w[t] = s1 + w[t-7] + s0 + w[t-16]
	}
	a, b, c, d, e, f, g, h := s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7]
	for t := range 64 {
		t1 := h + (rotateRight(e, 6) ^ rotateRight(e, 11) ^ rotateRight(e, 25)) + (e&f ^ ^e&g) + k[t] + w[t]
		t2 := (rotateRight(a, 2) ^ rotateRight(a, 13) ^ rotateRight(a, 22)) + (a&b ^ a&c ^ b&c)
		h, g, f, e, d, c, b, a = g, f, e, d+t1, c, b, a, t1+t2
	}
	for i, mixed := range [8]uint32{a, b, c, d, e, f, g, h} {
		s[i] += mixed
	}
}

// compressBlocks mixes in every whole block of bytes, and returns the rest.
func (s *state) compressBlocks(bytes []byte) []byte {
	for len(bytes) >= 64 {
		s.compress(bytes[:64])
		bytes = bytes[64:]
	}
	return bytes
}

func main() {
	s := initial
	var length uint64
	buffer := make([]byte, 65536+64)
	held := 0
	for {
		read, err := os.Stdin.Read(buffer[held : held+65536])
		length += uint64(read)
		held = copy(buffer, s.compressBlocks(buffer[:held+read]))
		if err == io.EOF {
			break
		}
		if err != nil {
			log.Fatal(err)
		}
	}

	// A one bit, noughts, and the length in bits, to whole blocks.
	last := append(buffer[:held:held], 0x80)
	for len(last)%64 != 56 {
		last = append(last, 0)
	}
	s.compressBlocks(binary.BigEndian.AppendUint64(last, length*8))

	for _, word := range s {
		fmt.Printf("%08x", word)
	}
	fmt.Println()
}
