0000000000011a10 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)>:
   11a10:	f3 0f 1e fa          	endbr64 
   11a14:	55                   	push   %rbp
   11a15:	48 89 e5             	mov    %rsp,%rbp
   11a18:	41 57                	push   %r15
   11a1a:	41 56                	push   %r14
   11a1c:	41 55                	push   %r13
   11a1e:	41 54                	push   %r12
   11a20:	53                   	push   %rbx
   11a21:	48 63 da             	movslq %edx,%rbx
   11a24:	48 83 e4 c0          	and    $0xffffffffffffffc0,%rsp
   11a28:	48 81 ec 80 06 00 00 	sub    $0x680,%rsp
   11a2f:	48 8b 45 10          	mov    0x10(%rbp),%rax
   11a33:	48 89 bc 24 b8 00 00 	mov    %rdi,0xb8(%rsp)
   11a3a:	00 
   11a3b:	48 89 df             	mov    %rbx,%rdi
   11a3e:	89 94 24 14 01 00 00 	mov    %edx,0x114(%rsp)
   11a45:	89 8c 24 44 01 00 00 	mov    %ecx,0x144(%rsp)
   11a4c:	44 89 44 24 7c       	mov    %r8d,0x7c(%rsp)
   11a51:	4c 89 8c 24 a0 00 00 	mov    %r9,0xa0(%rsp)
   11a58:	00 
   11a59:	48 89 84 24 98 00 00 	mov    %rax,0x98(%rsp)
   11a60:	00 
   11a61:	64 48 8b 04 25 28 00 	mov    %fs:0x28,%rax
   11a68:	00 00 
   11a6a:	48 89 84 24 78 06 00 	mov    %rax,0x678(%rsp)
   11a71:	00 
   11a72:	31 c0                	xor    %eax,%eax
   11a74:	48 89 d8             	mov    %rbx,%rax
   11a77:	48 c1 e0 06          	shl    $0x6,%rax
   11a7b:	48 c1 ef 3d          	shr    $0x3d,%rdi
   11a7f:	0f 85 15 16 00 00    	jne    1309a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x168a>
   11a85:	49 89 dd             	mov    %rbx,%r13
   11a88:	49 89 f4             	mov    %rsi,%r12
   11a8b:	49 c1 e5 08          	shl    $0x8,%r13
   11a8f:	48 85 c0             	test   %rax,%rax
   11a92:	0f 84 be 15 00 00    	je     13056 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1646>
   11a98:	4c 89 ef             	mov    %r13,%rdi
   11a9b:	e8 a0 1b ff ff       	call   3640 <operator new(unsigned long)@plt>
   11aa0:	4a 8d 34 28          	lea    (%rax,%r13,1),%rsi
   11aa4:	48 8d 78 04          	lea    0x4(%rax),%rdi
   11aa8:	48 89 84 24 08 01 00 	mov    %rax,0x108(%rsp)
   11aaf:	00 
   11ab0:	48 89 b4 24 b0 00 00 	mov    %rsi,0xb0(%rsp)
   11ab7:	00 
   11ab8:	c7 00 00 00 00 00    	movl   $0x0,(%rax)
   11abe:	48 39 f7             	cmp    %rsi,%rdi
   11ac1:	74 0b                	je     11ace <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xbe>
   11ac3:	49 8d 55 fc          	lea    -0x4(%r13),%rdx
   11ac7:	31 f6                	xor    %esi,%esi
   11ac9:	e8 a2 1a ff ff       	call   3570 <memset@plt>
   11ace:	48 89 d8             	mov    %rbx,%rax
   11ad1:	48 c1 e8 3d          	shr    $0x3d,%rax
   11ad5:	0f 85 b3 15 00 00    	jne    1308e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x167e>
   11adb:	4c 8d 2c 9d 00 00 00 	lea    0x0(,%rbx,4),%r13
   11ae2:	00 
   11ae3:	48 85 db             	test   %rbx,%rbx
   11ae6:	0f 84 e8 14 00 00    	je     12fd4 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x15c4>
   11aec:	4c 89 ef             	mov    %r13,%rdi
   11aef:	e8 4c 1b ff ff       	call   3640 <operator new(unsigned long)@plt>
   11af4:	4a 8d 3c 28          	lea    (%rax,%r13,1),%rdi
   11af8:	48 89 84 24 18 01 00 	mov    %rax,0x118(%rsp)
   11aff:	00 
   11b00:	48 89 bc 24 a8 00 00 	mov    %rdi,0xa8(%rsp)
   11b07:	00 
   11b08:	48 39 c7             	cmp    %rax,%rdi
   11b0b:	74 0d                	je     11b1a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x10a>
   11b0d:	48 89 c7             	mov    %rax,%rdi
   11b10:	4c 89 ea             	mov    %r13,%rdx
   11b13:	31 f6                	xor    %esi,%esi
   11b15:	e8 56 1a ff ff       	call   3570 <memset@plt>
   11b1a:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11b21:	85 ff                	test   %edi,%edi
   11b23:	0f 8e dc 01 00 00    	jle    11d05 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x2f5>
   11b29:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11b30:	48 8b 94 24 18 01 00 	mov    0x118(%rsp),%rdx
   11b37:	00 
   11b38:	48 8b 84 24 08 01 00 	mov    0x108(%rsp),%rax
   11b3f:	00 
   11b40:	62 f1 7d 48 6f 2d b6 	vmovdqa32 0x186b6(%rip),%zmm5        # 2a200 <_fini+0x210>
   11b47:	86 01 00 
   11b4a:	62 f1 7d 48 6f 25 ec 	vmovdqa32 0x186ec(%rip),%zmm4        # 2a240 <_fini+0x250>
   11b51:	86 01 00 
   11b54:	8d 4f ff             	lea    -0x1(%rdi),%ecx
   11b57:	48 c1 e1 09          	shl    $0x9,%rcx
   11b5b:	49 8d 8c 0c 00 02 00 	lea    0x200(%r12,%rcx,1),%rcx
   11b62:	00 
   11b63:	62 d1 7c 48 10 04 24 	vmovups (%r12),%zmm0
   11b6a:	62 d1 7c 48 10 14 24 	vmovups (%r12),%zmm2
   11b71:	49 81 c4 00 02 00 00 	add    $0x200,%r12
   11b78:	48 05 00 01 00 00    	add    $0x100,%rax
   11b7e:	62 d1 7c 48 10 5c 24 	vmovups -0x180(%r12),%zmm3
   11b85:	fa 
   11b86:	62 d2 5d 48 7f 44 24 	vpermt2ps -0x1c0(%r12),%zmm4,%zmm0
   11b8d:	f9 
   11b8e:	62 d2 55 48 7f 54 24 	vpermt2ps -0x1c0(%r12),%zmm5,%zmm2
   11b95:	f9 
   11b96:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11b9c:	62 f1 75 48 72 f0 10 	vpslld $0x10,%zmm0,%zmm1
   11ba3:	62 f1 7e 48 5b d2    	vcvttps2dq %zmm2,%zmm2
   11ba9:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11baf:	62 d2 55 48 7f 5c 24 	vpermt2ps -0x140(%r12),%zmm5,%zmm3
   11bb6:	fb 
   11bb7:	62 f1 75 48 eb ca    	vpord  %zmm2,%zmm1,%zmm1
   11bbd:	62 f1 7e 48 7f 48 fc 	vmovdqu32 %zmm1,-0x100(%rax)
   11bc4:	62 f2 6d 48 40 d2    	vpmulld %zmm2,%zmm2,%zmm2
   11bca:	62 d1 7c 48 10 4c 24 	vmovups -0x180(%r12),%zmm1
   11bd1:	fa 
   11bd2:	62 f1 7e 48 5b db    	vcvttps2dq %zmm3,%zmm3
   11bd8:	62 d2 5d 48 7f 4c 24 	vpermt2ps -0x140(%r12),%zmm4,%zmm1
   11bdf:	fb 
   11be0:	62 f1 7e 48 5b c9    	vcvttps2dq %zmm1,%zmm1
   11be6:	62 f1 4d 48 72 f1 10 	vpslld $0x10,%zmm1,%zmm6
   11bed:	62 f2 75 48 40 c9    	vpmulld %zmm1,%zmm1,%zmm1
   11bf3:	62 f1 4d 48 eb f3    	vpord  %zmm3,%zmm6,%zmm6
   11bf9:	62 f2 65 48 40 db    	vpmulld %zmm3,%zmm3,%zmm3
   11bff:	62 f1 7e 48 7f 70 fd 	vmovdqu32 %zmm6,-0xc0(%rax)
   11c06:	62 f1 7d 48 fe d2    	vpaddd %zmm2,%zmm0,%zmm2
   11c0c:	62 d1 7c 48 10 44 24 	vmovups -0x100(%r12),%zmm0
   11c13:	fc 
   11c14:	62 d2 5d 48 7f 44 24 	vpermt2ps -0xc0(%r12),%zmm4,%zmm0
   11c1b:	fd 
   11c1c:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11c22:	62 f1 65 48 fe d9    	vpaddd %zmm1,%zmm3,%zmm3
   11c28:	62 d1 7c 48 10 4c 24 	vmovups -0x100(%r12),%zmm1
   11c2f:	fc 
   11c30:	62 f1 6d 48 fe d3    	vpaddd %zmm3,%zmm2,%zmm2
   11c36:	62 f1 65 48 72 f0 10 	vpslld $0x10,%zmm0,%zmm3
   11c3d:	62 d2 55 48 7f 4c 24 	vpermt2ps -0xc0(%r12),%zmm5,%zmm1
   11c44:	fd 
   11c45:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11c4b:	62 f1 7e 48 5b c9    	vcvttps2dq %zmm1,%zmm1
   11c51:	62 f1 65 48 eb d9    	vpord  %zmm1,%zmm3,%zmm3
   11c57:	62 f2 75 48 40 c9    	vpmulld %zmm1,%zmm1,%zmm1
   11c5d:	62 f1 7e 48 7f 58 fe 	vmovdqu32 %zmm3,-0x80(%rax)
   11c64:	62 f1 7d 48 fe c9    	vpaddd %zmm1,%zmm0,%zmm1
   11c6a:	62 d1 7c 48 10 44 24 	vmovups -0x80(%r12),%zmm0
   11c71:	fe 
   11c72:	62 f1 75 48 fe ca    	vpaddd %zmm2,%zmm1,%zmm1
   11c78:	62 d1 7c 48 10 54 24 	vmovups -0x80(%r12),%zmm2
   11c7f:	fe 
   11c80:	62 d2 55 48 7f 44 24 	vpermt2ps -0x40(%r12),%zmm5,%zmm0
   11c87:	ff 
   11c88:	62 d2 5d 48 7f 54 24 	vpermt2ps -0x40(%r12),%zmm4,%zmm2
   11c8f:	ff 
   11c90:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11c96:	62 f1 7e 48 5b d2    	vcvttps2dq %zmm2,%zmm2
   11c9c:	62 f1 65 48 72 f2 10 	vpslld $0x10,%zmm2,%zmm3
   11ca3:	62 f2 6d 48 40 d2    	vpmulld %zmm2,%zmm2,%zmm2
   11ca9:	62 f1 65 48 eb d8    	vpord  %zmm0,%zmm3,%zmm3
   11caf:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11cb5:	62 f1 7e 48 7f 58 ff 	vmovdqu32 %zmm3,-0x40(%rax)
   11cbc:	62 f1 7d 48 fe c2    	vpaddd %zmm2,%zmm0,%zmm0
   11cc2:	62 f1 7d 48 fe c1    	vpaddd %zmm1,%zmm0,%zmm0
   11cc8:	62 f3 fd 48 3b c1 01 	vextracti64x4 $0x1,%zmm0,%ymm1
   11ccf:	c5 f5 fe c8          	vpaddd %ymm0,%ymm1,%ymm1
   11cd3:	c4 e3 7d 39 c8 01    	vextracti128 $0x1,%ymm1,%xmm0
   11cd9:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11cdd:	c5 f1 73 d8 08       	vpsrldq $0x8,%xmm0,%xmm1
   11ce2:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11ce6:	c5 f1 73 d8 04       	vpsrldq $0x4,%xmm0,%xmm1
   11ceb:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11cef:	c5 f9 7e c6          	vmovd  %xmm0,%esi
   11cf3:	01 32                	add    %esi,(%rdx)
   11cf5:	48 83 c2 04          	add    $0x4,%rdx
   11cf9:	49 39 cc             	cmp    %rcx,%r12
   11cfc:	0f 85 61 fe ff ff    	jne    11b63 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x153>
   11d02:	c5 f8 77             	vzeroupper 
   11d05:	4c 8d 24 5b          	lea    (%rbx,%rbx,2),%r12
   11d09:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11d0d:	c5 fa 7f 84 24 e8 01 	vmovdqu %xmm0,0x1e8(%rsp)
   11d14:	00 00 
   11d16:	49 c1 e4 03          	shl    $0x3,%r12
   11d1a:	4c 89 e7             	mov    %r12,%rdi
   11d1d:	e8 1e 19 ff ff       	call   3640 <operator new(unsigned long)@plt>
   11d22:	c4 e1 f9 6e f8       	vmovq  %rax,%xmm7
   11d27:	49 01 c4             	add    %rax,%r12
   11d2a:	48 89 84 24 48 01 00 	mov    %rax,0x148(%rsp)
   11d31:	00 
   11d32:	48 8d 43 ff          	lea    -0x1(%rbx),%rax
   11d36:	c5 c1 6c c7          	vpunpcklqdq %xmm7,%xmm7,%xmm0
   11d3a:	4c 89 a4 24 20 01 00 	mov    %r12,0x120(%rsp)
   11d41:	00 
   11d42:	4c 89 a4 24 f0 01 00 	mov    %r12,0x1f0(%rsp)
   11d49:	00 
   11d4a:	c5 f9 7f 84 24 e0 01 	vmovdqa %xmm0,0x1e0(%rsp)
   11d51:	00 00 
   11d53:	48 83 f8 06          	cmp    $0x6,%rax
   11d57:	0f 86 12 13 00 00    	jbe    1306f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x165f>
   11d5d:	48 89 da             	mov    %rbx,%rdx
   11d60:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11d67:	00 
   11d68:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11d6c:	48 c1 ea 03          	shr    $0x3,%rdx
   11d70:	48 8d 14 52          	lea    (%rdx,%rdx,2),%rdx
   11d74:	48 89 f8             	mov    %rdi,%rax
   11d77:	48 c1 e2 06          	shl    $0x6,%rdx
   11d7b:	48 01 fa             	add    %rdi,%rdx
   11d7e:	62 f1 fe 48 7f 00    	vmovdqu64 %zmm0,(%rax)
   11d84:	48 05 c0 00 00 00    	add    $0xc0,%rax
   11d8a:	62 f1 fe 48 7f 40 fe 	vmovdqu64 %zmm0,-0x80(%rax)
   11d91:	62 f1 fe 48 7f 40 ff 	vmovdqu64 %zmm0,-0x40(%rax)
   11d98:	48 39 c2             	cmp    %rax,%rdx
   11d9b:	75 e1                	jne    11d7e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x36e>
   11d9d:	48 89 da             	mov    %rbx,%rdx
   11da0:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11da7:	00 
   11da8:	48 89 d9             	mov    %rbx,%rcx
   11dab:	48 83 e2 f8          	and    $0xfffffffffffffff8,%rdx
   11daf:	48 8d 04 52          	lea    (%rdx,%rdx,2),%rax
   11db3:	48 29 d1             	sub    %rdx,%rcx
   11db6:	48 8d 04 c7          	lea    (%rdi,%rax,8),%rax
   11dba:	48 39 d3             	cmp    %rdx,%rbx
   11dbd:	0f 84 8f 00 00 00    	je     11e52 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11dc3:	48 29 d3             	sub    %rdx,%rbx
   11dc6:	48 8d 73 ff          	lea    -0x1(%rbx),%rsi
   11dca:	48 83 fe 03          	cmp    $0x3,%rsi
   11dce:	76 39                	jbe    11e09 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x3f9>
   11dd0:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11dd7:	00 
   11dd8:	48 8d 14 52          	lea    (%rdx,%rdx,2),%rdx
   11ddc:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11de0:	48 8d 14 d7          	lea    (%rdi,%rdx,8),%rdx
   11de4:	c5 fe 7f 02          	vmovdqu %ymm0,(%rdx)
   11de8:	c5 fe 7f 42 20       	vmovdqu %ymm0,0x20(%rdx)
   11ded:	c5 fe 7f 42 40       	vmovdqu %ymm0,0x40(%rdx)
   11df2:	48 89 da             	mov    %rbx,%rdx
   11df5:	48 83 e2 fc          	and    $0xfffffffffffffffc,%rdx
   11df9:	48 8d 34 52          	lea    (%rdx,%rdx,2),%rsi
   11dfd:	48 29 d1             	sub    %rdx,%rcx
   11e00:	48 8d 04 f0          	lea    (%rax,%rsi,8),%rax
   11e04:	48 39 da             	cmp    %rbx,%rdx
   11e07:	74 49                	je     11e52 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e09:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11e0d:	48 c7 40 10 00 00 00 	movq   $0x0,0x10(%rax)
   11e14:	00 
   11e15:	c5 fa 7f 00          	vmovdqu %xmm0,(%rax)
   11e19:	48 83 f9 01          	cmp    $0x1,%rcx
   11e1d:	74 33                	je     11e52 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e1f:	48 c7 40 28 00 00 00 	movq   $0x0,0x28(%rax)
   11e26:	00 
   11e27:	c5 fa 7f 40 18       	vmovdqu %xmm0,0x18(%rax)
   11e2c:	48 83 f9 02          	cmp    $0x2,%rcx
   11e30:	74 20                	je     11e52 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e32:	48 c7 40 40 00 00 00 	movq   $0x0,0x40(%rax)
   11e39:	00 
   11e3a:	c5 fa 7f 40 30       	vmovdqu %xmm0,0x30(%rax)
   11e3f:	48 83 f9 03          	cmp    $0x3,%rcx
   11e43:	74 0d                	je     11e52 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e45:	48 c7 40 58 00 00 00 	movq   $0x0,0x58(%rax)
   11e4c:	00 
   11e4d:	c5 fa 7f 40 48       	vmovdqu %xmm0,0x48(%rax)
   11e52:	48 8b 84 24 20 01 00 	mov    0x120(%rsp),%rax
   11e59:	00 
   11e5a:	4c 63 a4 24 44 01 00 	movslq 0x144(%rsp),%r12
   11e61:	00 
   11e62:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   11e69:	00 
   11e6a:	48 89 84 24 e8 01 00 	mov    %rax,0x1e8(%rsp)
   11e71:	00 
   11e72:	c5 f8 77             	vzeroupper 
   11e75:	4c 89 e6             	mov    %r12,%rsi
   11e78:	48 89 df             	mov    %rbx,%rdi
   11e7b:	e8 00 18 ff ff       	call   3680 <std::vector<Hit, std::allocator<Hit> >::reserve(unsigned long)@plt>
   11e80:	48 83 c3 18          	add    $0x18,%rbx
   11e84:	48 39 9c 24 20 01 00 	cmp    %rbx,0x120(%rsp)
   11e8b:	00 
   11e8c:	75 e7                	jne    11e75 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x465>
   11e8e:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   11e95:	00 
   11e96:	8b 00                	mov    (%rax),%eax
   11e98:	85 c0                	test   %eax,%eax
   11e9a:	0f 8e 23 0c 00 00    	jle    12ac3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x10b3>
   11ea0:	c7 84 24 04 01 00 00 	movl   $0x0,0x104(%rsp)
   11ea7:	00 00 00 00 
   11eab:	48 63 54 24 7c       	movslq 0x7c(%rsp),%rdx
   11eb0:	48 c7 84 24 80 00 00 	movq   $0x0,0x80(%rsp)
   11eb7:	00 00 00 00 00 
   11ebc:	48 8d 1c 95 00 00 00 	lea    0x0(,%rdx,4),%rbx
   11ec3:	00 
   11ec4:	48 89 5c 24 68       	mov    %rbx,0x68(%rsp)
   11ec9:	48 8d 9c 24 d8 01 00 	lea    0x1d8(%rsp),%rbx
   11ed0:	00 
   11ed1:	48 89 9c 24 58 01 00 	mov    %rbx,0x158(%rsp)
   11ed8:	00 
   11ed9:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   11ee0:	8b 5c 24 7c          	mov    0x7c(%rsp),%ebx
   11ee4:	8b 8c 24 14 01 00 00 	mov    0x114(%rsp),%ecx
   11eeb:	89 bc 24 30 01 00 00 	mov    %edi,0x130(%rsp)
   11ef2:	89 7c 24 78          	mov    %edi,0x78(%rsp)
   11ef6:	01 df                	add    %ebx,%edi
   11ef8:	89 bc 24 04 01 00 00 	mov    %edi,0x104(%rsp)
   11eff:	85 c9                	test   %ecx,%ecx
   11f01:	0f 8e a2 0b 00 00    	jle    12aa9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   11f07:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   11f0e:	00 
   11f0f:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11f16:	c7 84 24 50 01 00 00 	movl   $0x0,0x150(%rsp)
   11f1d:	00 00 00 00 
   11f21:	8d 77 ff             	lea    -0x1(%rdi),%esi
   11f24:	48 89 9c 24 90 00 00 	mov    %rbx,0x90(%rsp)
   11f2b:	00 
   11f2c:	48 8b 9c 24 18 01 00 	mov    0x118(%rsp),%rbx
   11f33:	00 
   11f34:	89 b4 24 00 01 00 00 	mov    %esi,0x100(%rsp)
   11f3b:	83 e6 f0             	and    $0xfffffff0,%esi
   11f3e:	48 89 9c 24 28 01 00 	mov    %rbx,0x128(%rsp)
   11f45:	00 
   11f46:	8d 5e 10             	lea    0x10(%rsi),%ebx
   11f49:	89 5c 24 74          	mov    %ebx,0x74(%rsp)
   11f4d:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   11f54:	39 f8                	cmp    %edi,%eax
   11f56:	0f 4e f8             	cmovle %eax,%edi
   11f59:	39 bc 24 30 01 00 00 	cmp    %edi,0x130(%rsp)
   11f60:	0f 8d 43 0b 00 00    	jge    12aa9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   11f66:	4c 63 bc 24 00 01 00 	movslq 0x100(%rsp),%r15
   11f6d:	00 
   11f6e:	4c 63 b4 24 50 01 00 	movslq 0x150(%rsp),%r14
   11f75:	00 
   11f76:	4d 63 df             	movslq %r15d,%r11
   11f79:	41 8d 56 01          	lea    0x1(%r14),%edx
   11f7d:	45 8d 56 07          	lea    0x7(%r14),%r10d
   11f81:	45 39 fe             	cmp    %r15d,%r14d
   11f84:	4d 0f 4e de          	cmovle %r14,%r11
   11f88:	49 c1 e3 08          	shl    $0x8,%r11
   11f8c:	44 39 fa             	cmp    %r15d,%edx
   11f8f:	41 0f 4f d7          	cmovg  %r15d,%edx
   11f93:	4c 63 ca             	movslq %edx,%r9
   11f96:	41 8d 56 02          	lea    0x2(%r14),%edx
   11f9a:	49 c1 e1 08          	shl    $0x8,%r9
   11f9e:	44 39 fa             	cmp    %r15d,%edx
   11fa1:	41 0f 4f d7          	cmovg  %r15d,%edx
   11fa5:	4c 63 c2             	movslq %edx,%r8
   11fa8:	41 8d 56 03          	lea    0x3(%r14),%edx
   11fac:	49 c1 e0 08          	shl    $0x8,%r8
   11fb0:	48 63 fa             	movslq %edx,%rdi
   11fb3:	44 39 fa             	cmp    %r15d,%edx
   11fb6:	49 0f 4f ff          	cmovg  %r15,%rdi
   11fba:	41 8d 56 04          	lea    0x4(%r14),%edx
   11fbe:	48 63 f2             	movslq %edx,%rsi
   11fc1:	48 c1 e7 08          	shl    $0x8,%rdi
   11fc5:	44 39 fa             	cmp    %r15d,%edx
   11fc8:	41 8d 56 05          	lea    0x5(%r14),%edx
   11fcc:	49 0f 4f f7          	cmovg  %r15,%rsi
   11fd0:	48 63 ca             	movslq %edx,%rcx
   11fd3:	48 c1 e6 08          	shl    $0x8,%rsi
   11fd7:	44 39 fa             	cmp    %r15d,%edx
   11fda:	41 8d 56 06          	lea    0x6(%r14),%edx
   11fde:	49 0f 4f cf          	cmovg  %r15,%rcx
   11fe2:	48 c1 e1 08          	shl    $0x8,%rcx
   11fe6:	44 39 fa             	cmp    %r15d,%edx
   11fe9:	41 0f 4f d7          	cmovg  %r15d,%edx
   11fed:	48 63 d2             	movslq %edx,%rdx
   11ff0:	48 c1 e2 08          	shl    $0x8,%rdx
   11ff4:	45 39 fa             	cmp    %r15d,%r10d
   11ff7:	45 0f 4f d7          	cmovg  %r15d,%r10d
   11ffb:	4d 63 d2             	movslq %r10d,%r10
   11ffe:	4c 89 d3             	mov    %r10,%rbx
   12001:	45 8d 56 08          	lea    0x8(%r14),%r10d
   12005:	48 c1 e3 08          	shl    $0x8,%rbx
   12009:	45 39 fa             	cmp    %r15d,%r10d
   1200c:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12010:	4d 63 d2             	movslq %r10d,%r10
   12013:	49 c1 e2 08          	shl    $0x8,%r10
   12017:	4d 89 d4             	mov    %r10,%r12
   1201a:	45 8d 56 09          	lea    0x9(%r14),%r10d
   1201e:	45 39 fa             	cmp    %r15d,%r10d
   12021:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12025:	4d 63 d2             	movslq %r10d,%r10
   12028:	49 c1 e2 08          	shl    $0x8,%r10
   1202c:	4d 89 d5             	mov    %r10,%r13
   1202f:	45 8d 56 0a          	lea    0xa(%r14),%r10d
   12033:	45 39 fa             	cmp    %r15d,%r10d
   12036:	45 0f 4f d7          	cmovg  %r15d,%r10d
   1203a:	4d 63 d2             	movslq %r10d,%r10
   1203d:	4d 89 d6             	mov    %r10,%r14
   12040:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   12047:	00 
   12048:	49 c1 e6 08          	shl    $0x8,%r14
   1204c:	41 83 c2 0b          	add    $0xb,%r10d
   12050:	45 39 fa             	cmp    %r15d,%r10d
   12053:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12057:	4d 63 d2             	movslq %r10d,%r10
   1205a:	4d 89 d7             	mov    %r10,%r15
   1205d:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   12064:	00 
   12065:	49 c1 e7 08          	shl    $0x8,%r15
   12069:	4c 89 bc 24 b8 01 00 	mov    %r15,0x1b8(%rsp)
   12070:	00 
   12071:	44 8b bc 24 00 01 00 	mov    0x100(%rsp),%r15d
   12078:	00 
   12079:	41 83 c2 0c          	add    $0xc,%r10d
   1207d:	45 39 fa             	cmp    %r15d,%r10d
   12080:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12084:	4d 63 d2             	movslq %r10d,%r10
   12087:	49 c1 e2 08          	shl    $0x8,%r10
   1208b:	4c 89 94 24 88 01 00 	mov    %r10,0x188(%rsp)
   12092:	00 
   12093:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   1209a:	00 
   1209b:	41 83 c2 0d          	add    $0xd,%r10d
   1209f:	45 39 fa             	cmp    %r15d,%r10d
   120a2:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120a6:	4d 63 d2             	movslq %r10d,%r10
   120a9:	49 c1 e2 08          	shl    $0x8,%r10
   120ad:	4c 89 94 24 80 01 00 	mov    %r10,0x180(%rsp)
   120b4:	00 
   120b5:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   120bc:	00 
   120bd:	41 83 c2 0e          	add    $0xe,%r10d
   120c1:	45 39 fa             	cmp    %r15d,%r10d
   120c4:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120c8:	4d 63 d2             	movslq %r10d,%r10
   120cb:	49 c1 e2 08          	shl    $0x8,%r10
   120cf:	4c 89 94 24 78 01 00 	mov    %r10,0x178(%rsp)
   120d6:	00 
   120d7:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   120de:	00 
   120df:	41 83 c2 0f          	add    $0xf,%r10d
   120e3:	45 39 fa             	cmp    %r15d,%r10d
   120e6:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120ea:	4d 63 d2             	movslq %r10d,%r10
   120ed:	49 c1 e2 08          	shl    $0x8,%r10
   120f1:	4c 89 94 24 70 01 00 	mov    %r10,0x170(%rsp)
   120f8:	00 
   120f9:	44 8b 94 24 14 01 00 	mov    0x114(%rsp),%r10d
   12100:	00 
   12101:	44 2b 94 24 50 01 00 	sub    0x150(%rsp),%r10d
   12108:	00 
   12109:	45 89 d7             	mov    %r10d,%r15d
   1210c:	41 ba 10 00 00 00    	mov    $0x10,%r10d
   12112:	45 39 d7             	cmp    %r10d,%r15d
   12115:	44 89 bc 24 40 01 00 	mov    %r15d,0x140(%rsp)
   1211c:	00 
   1211d:	45 89 d7             	mov    %r10d,%r15d
   12120:	44 0f 4e bc 24 40 01 	cmovle 0x140(%rsp),%r15d
   12127:	00 00 
   12129:	4c 8b 94 24 08 01 00 	mov    0x108(%rsp),%r10
   12130:	00 
   12131:	44 89 bc 24 40 01 00 	mov    %r15d,0x140(%rsp)
   12138:	00 
   12139:	44 8b 7c 24 78       	mov    0x78(%rsp),%r15d
   1213e:	4c 01 d6             	add    %r10,%rsi
   12141:	4d 01 d3             	add    %r10,%r11
   12144:	4d 01 d1             	add    %r10,%r9
   12147:	4c 01 d7             	add    %r10,%rdi
   1214a:	41 83 c7 08          	add    $0x8,%r15d
   1214e:	48 89 74 24 60       	mov    %rsi,0x60(%rsp)
   12153:	49 8d 34 0a          	lea    (%r10,%rcx,1),%rsi
   12157:	4c 01 d3             	add    %r10,%rbx
   1215a:	44 89 bc 24 b0 01 00 	mov    %r15d,0x1b0(%rsp)
   12161:	00 
   12162:	4c 8b bc 24 80 00 00 	mov    0x80(%rsp),%r15
   12169:	00 
   1216a:	4c 89 9c 24 a8 01 00 	mov    %r11,0x1a8(%rsp)
   12171:	00 
   12172:	4f 8d 1c 02          	lea    (%r10,%r8,1),%r11
   12176:	4c 89 bc 24 88 00 00 	mov    %r15,0x88(%rsp)
   1217d:	00 
   1217e:	44 8b bc 24 30 01 00 	mov    0x130(%rsp),%r15d
   12185:	00 
   12186:	48 89 74 24 58       	mov    %rsi,0x58(%rsp)
   1218b:	49 8d 34 12          	lea    (%r10,%rdx,1),%rsi
   1218f:	4c 89 8c 24 a0 01 00 	mov    %r9,0x1a0(%rsp)
   12196:	00 
   12197:	4d 89 d1             	mov    %r10,%r9
   1219a:	48 89 bc 24 90 01 00 	mov    %rdi,0x190(%rsp)
   121a1:	00 
   121a2:	4c 89 d7             	mov    %r10,%rdi
   121a5:	48 89 74 24 50       	mov    %rsi,0x50(%rsp)
   121aa:	44 89 bc 24 54 01 00 	mov    %r15d,0x154(%rsp)
   121b1:	00 
   121b2:	4c 89 9c 24 98 01 00 	mov    %r11,0x198(%rsp)
   121b9:	00 
   121ba:	48 89 5c 24 48       	mov    %rbx,0x48(%rsp)
   121bf:	4b 8d 1c 22          	lea    (%r10,%r12,1),%rbx
   121c3:	48 8b b4 24 b8 01 00 	mov    0x1b8(%rsp),%rsi
   121ca:	00 
   121cb:	48 89 5c 24 40       	mov    %rbx,0x40(%rsp)
   121d0:	4b 8d 1c 2a          	lea    (%r10,%r13,1),%rbx
   121d4:	48 89 5c 24 38       	mov    %rbx,0x38(%rsp)
   121d9:	4b 8d 1c 32          	lea    (%r10,%r14,1),%rbx
   121dd:	48 89 5c 24 30       	mov    %rbx,0x30(%rsp)
   121e2:	49 8d 1c 32          	lea    (%r10,%rsi,1),%rbx
   121e6:	4c 8b 94 24 88 01 00 	mov    0x188(%rsp),%r10
   121ed:	00 
   121ee:	48 89 5c 24 28       	mov    %rbx,0x28(%rsp)
   121f3:	4b 8d 34 11          	lea    (%r9,%r10,1),%rsi
   121f7:	4c 8b 94 24 80 01 00 	mov    0x180(%rsp),%r10
   121fe:	00 
   121ff:	48 89 74 24 20       	mov    %rsi,0x20(%rsp)
   12204:	4b 8d 1c 11          	lea    (%r9,%r10,1),%rbx
   12208:	4c 8b 94 24 78 01 00 	mov    0x178(%rsp),%r10
   1220f:	00 
   12210:	48 89 5c 24 18       	mov    %rbx,0x18(%rsp)
   12215:	4b 8d 34 11          	lea    (%r9,%r10,1),%rsi
   12219:	4c 8b 94 24 70 01 00 	mov    0x170(%rsp),%r10
   12220:	00 
   12221:	48 89 74 24 10       	mov    %rsi,0x10(%rsp)
   12226:	4c 01 d7             	add    %r10,%rdi
   12229:	48 89 7c 24 08       	mov    %rdi,0x8(%rsp)
   1222e:	c5 d9 ef e4          	vpxor  %xmm4,%xmm4,%xmm4
   12232:	48 8b 74 24 60       	mov    0x60(%rsp),%rsi
   12237:	48 8b 7c 24 58       	mov    0x58(%rsp),%rdi
   1223c:	89 84 24 b8 01 00 00 	mov    %eax,0x1b8(%rsp)
   12243:	4c 8b 44 24 50       	mov    0x50(%rsp),%r8
   12248:	4c 8b 4c 24 48       	mov    0x48(%rsp),%r9
   1224d:	62 f1 fd 48 6f ec    	vmovdqa64 %zmm4,%zmm5
   12253:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x280(%rsp)
   1225a:	0a 
   1225b:	4c 8b 54 24 40       	mov    0x40(%rsp),%r10
   12260:	4c 8b 5c 24 38       	mov    0x38(%rsp),%r11
   12265:	62 f1 fd 48 6f f4    	vmovdqa64 %zmm4,%zmm6
   1226b:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x2c0(%rsp)
   12272:	0b 
   12273:	4c 8b 64 24 28       	mov    0x28(%rsp),%r12
   12278:	4c 8b 6c 24 20       	mov    0x20(%rsp),%r13
   1227d:	62 f1 fd 48 6f fc    	vmovdqa64 %zmm4,%zmm7
   12283:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x300(%rsp)
   1228a:	0c 
   1228b:	4c 8b 74 24 18       	mov    0x18(%rsp),%r14
   12290:	8b 9c 24 54 01 00 00 	mov    0x154(%rsp),%ebx
   12297:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x340(%rsp)
   1229e:	0d 
   1229f:	62 e1 fd 48 6f cc    	vmovdqa64 %zmm4,%zmm17
   122a5:	4c 8b 7c 24 10       	mov    0x10(%rsp),%r15
   122aa:	62 e1 fd 08 6e 54 24 	vmovq  0x8(%rsp),%xmm18
   122b1:	01 
   122b2:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x380(%rsp)
   122b9:	0e 
   122ba:	62 e1 fd 48 6f c4    	vmovdqa64 %zmm4,%zmm16
   122c0:	85 db                	test   %ebx,%ebx
   122c2:	8d 4b 07             	lea    0x7(%rbx),%ecx
   122c5:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x3c0(%rsp)
   122cc:	0f 
   122cd:	62 71 fd 48 6f fc    	vmovdqa64 %zmm4,%zmm15
   122d3:	0f 49 cb             	cmovns %ebx,%ecx
   122d6:	31 d2                	xor    %edx,%edx
   122d8:	48 8b 9c 24 b8 00 00 	mov    0xb8(%rsp),%rbx
   122df:	00 
   122e0:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x400(%rsp)
   122e7:	10 
   122e8:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x440(%rsp)
   122ef:	11 
   122f0:	62 71 fd 48 6f f4    	vmovdqa64 %zmm4,%zmm14
   122f6:	62 71 fd 48 6f ec    	vmovdqa64 %zmm4,%zmm13
   122fc:	c1 f9 03             	sar    $0x3,%ecx
   122ff:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x480(%rsp)
   12306:	12 
   12307:	62 71 fd 48 6f e4    	vmovdqa64 %zmm4,%zmm12
   1230d:	62 71 fd 48 6f dc    	vmovdqa64 %zmm4,%zmm11
   12313:	48 63 c9             	movslq %ecx,%rcx
   12316:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x4c0(%rsp)
   1231d:	13 
   1231e:	62 71 fd 48 6f d4    	vmovdqa64 %zmm4,%zmm10
   12324:	62 71 fd 48 6f cc    	vmovdqa64 %zmm4,%zmm9
   1232a:	48 c1 e1 0a          	shl    $0xa,%rcx
   1232e:	48 03 4b 20          	add    0x20(%rbx),%rcx
   12332:	48 8b 5c 24 30       	mov    0x30(%rsp),%rbx
   12337:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x500(%rsp)
   1233e:	14 
   1233f:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x540(%rsp)
   12346:	15 
   12347:	48 89 c8             	mov    %rcx,%rax
   1234a:	62 71 fd 48 6f c4    	vmovdqa64 %zmm4,%zmm8
   12350:	62 f1 fd 48 6f dc    	vmovdqa64 %zmm4,%zmm3
   12356:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x580(%rsp)
   1235d:	16 
   1235e:	62 f1 fd 48 6f d4    	vmovdqa64 %zmm4,%zmm2
   12364:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x5c0(%rsp)
   1236b:	17 
   1236c:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x600(%rsp)
   12373:	18 
   12374:	0f 1f 40 00          	nopl   0x0(%rax)
   12378:	c5 fa 6f 04 90       	vmovdqu (%rax,%rdx,4),%xmm0
   1237d:	8b 8c 24 b0 01 00 00 	mov    0x1b0(%rsp),%ecx
   12384:	c5 f1 ef c9          	vpxor  %xmm1,%xmm1,%xmm1
   12388:	39 8c 24 b8 01 00 00 	cmp    %ecx,0x1b8(%rsp)
   1238f:	7e 09                	jle    1239a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x98a>
   12391:	c5 fa 6f 8c 90 00 04 	vmovdqu 0x400(%rax,%rdx,4),%xmm1
   12398:	00 00 
   1239a:	48 8b 8c 24 a8 01 00 	mov    0x1a8(%rsp),%rcx
   123a1:	00 
   123a2:	c4 e3 7d 38 c1 01    	vinserti128 $0x1,%xmm1,%ymm0,%ymm0
   123a8:	62 f2 7d 48 30 c0    	vpmovzxbw %ymm0,%zmm0
   123ae:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   123b5:	48 8b 8c 24 a0 01 00 	mov    0x1a0(%rsp),%rcx
   123bc:	00 
   123bd:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   123c3:	62 b1 75 48 fe c9    	vpaddd %zmm17,%zmm1,%zmm1
   123c9:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x240(%rsp)
   123d0:	09 
   123d1:	62 e1 fd 48 6f c9    	vmovdqa64 %zmm1,%zmm17
   123d7:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   123de:	48 8b 8c 24 98 01 00 	mov    0x198(%rsp),%rcx
   123e5:	00 
   123e6:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   123ec:	62 b1 75 48 fe c8    	vpaddd %zmm16,%zmm1,%zmm1
   123f2:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x280(%rsp)
   123f9:	0a 
   123fa:	62 e1 fd 48 6f c1    	vmovdqa64 %zmm1,%zmm16
   12400:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   12407:	48 8b 8c 24 90 01 00 	mov    0x190(%rsp),%rcx
   1240e:	00 
   1240f:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12415:	62 d1 75 48 fe cf    	vpaddd %zmm15,%zmm1,%zmm1
   1241b:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x2c0(%rsp)
   12422:	0b 
   12423:	62 71 fd 48 6f f9    	vmovdqa64 %zmm1,%zmm15
   12429:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   12430:	62 e1 fd 08 7e d1    	vmovq  %xmm18,%rcx
   12436:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1243c:	62 d1 75 48 fe ce    	vpaddd %zmm14,%zmm1,%zmm1
   12442:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x300(%rsp)
   12449:	0c 
   1244a:	62 71 fd 48 6f f1    	vmovdqa64 %zmm1,%zmm14
   12450:	62 f2 7d 48 58 0c 16 	vpbroadcastd (%rsi,%rdx,1),%zmm1
   12457:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1245d:	62 d1 75 48 fe cd    	vpaddd %zmm13,%zmm1,%zmm1
   12463:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x340(%rsp)
   1246a:	0d 
   1246b:	62 71 fd 48 6f e9    	vmovdqa64 %zmm1,%zmm13
   12471:	62 f2 7d 48 58 0c 17 	vpbroadcastd (%rdi,%rdx,1),%zmm1
   12478:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1247e:	62 d1 75 48 fe cc    	vpaddd %zmm12,%zmm1,%zmm1
   12484:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x380(%rsp)
   1248b:	0e 
   1248c:	62 71 fd 48 6f e1    	vmovdqa64 %zmm1,%zmm12
   12492:	62 d2 7d 48 58 0c 10 	vpbroadcastd (%r8,%rdx,1),%zmm1
   12499:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1249f:	62 d1 75 48 fe cb    	vpaddd %zmm11,%zmm1,%zmm1
   124a5:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x3c0(%rsp)
   124ac:	0f 
   124ad:	62 71 fd 48 6f d9    	vmovdqa64 %zmm1,%zmm11
   124b3:	62 d2 7d 48 58 0c 11 	vpbroadcastd (%r9,%rdx,1),%zmm1
   124ba:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   124c0:	62 d1 75 48 fe ca    	vpaddd %zmm10,%zmm1,%zmm1
   124c6:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x400(%rsp)
   124cd:	10 
   124ce:	62 71 fd 48 6f d1    	vmovdqa64 %zmm1,%zmm10
   124d4:	62 d2 7d 48 58 0c 12 	vpbroadcastd (%r10,%rdx,1),%zmm1
   124db:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   124e1:	62 d1 75 48 fe c9    	vpaddd %zmm9,%zmm1,%zmm1
   124e7:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x440(%rsp)
   124ee:	11 
   124ef:	62 71 fd 48 6f c9    	vmovdqa64 %zmm1,%zmm9
   124f5:	62 d2 7d 48 58 0c 13 	vpbroadcastd (%r11,%rdx,1),%zmm1
   124fc:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12502:	62 d1 75 48 fe c8    	vpaddd %zmm8,%zmm1,%zmm1
   12508:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x480(%rsp)
   1250f:	12 
   12510:	62 71 fd 48 6f c1    	vmovdqa64 %zmm1,%zmm8
   12516:	62 f2 7d 48 58 0c 13 	vpbroadcastd (%rbx,%rdx,1),%zmm1
   1251d:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12523:	62 f1 75 48 fe cf    	vpaddd %zmm7,%zmm1,%zmm1
   12529:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x4c0(%rsp)
   12530:	13 
   12531:	62 f1 fd 48 6f f9    	vmovdqa64 %zmm1,%zmm7
   12537:	62 d2 7d 48 58 0c 14 	vpbroadcastd (%r12,%rdx,1),%zmm1
   1253e:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12544:	62 f1 75 48 fe ce    	vpaddd %zmm6,%zmm1,%zmm1
   1254a:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x500(%rsp)
   12551:	14 
   12552:	62 f1 fd 48 6f f1    	vmovdqa64 %zmm1,%zmm6
   12558:	62 d2 7d 48 58 4c 15 	vpbroadcastd 0x0(%r13,%rdx,1),%zmm1
   1255f:	00 
   12560:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12566:	62 f1 75 48 fe cd    	vpaddd %zmm5,%zmm1,%zmm1
   1256c:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x540(%rsp)
   12573:	15 
   12574:	62 f1 fd 48 6f e9    	vmovdqa64 %zmm1,%zmm5
   1257a:	62 d2 7d 48 58 0c 16 	vpbroadcastd (%r14,%rdx,1),%zmm1
   12581:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12587:	62 f1 75 48 fe cc    	vpaddd %zmm4,%zmm1,%zmm1
   1258d:	62 f1 fd 48 6f e1    	vmovdqa64 %zmm1,%zmm4
   12593:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x580(%rsp)
   1259a:	16 
   1259b:	62 d2 7d 48 58 0c 17 	vpbroadcastd (%r15,%rdx,1),%zmm1
   125a2:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   125a8:	62 f1 75 48 fe cb    	vpaddd %zmm3,%zmm1,%zmm1
   125ae:	62 f1 fd 48 6f d9    	vmovdqa64 %zmm1,%zmm3
   125b4:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x5c0(%rsp)
   125bb:	17 
   125bc:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   125c3:	48 83 c2 04          	add    $0x4,%rdx
   125c7:	62 f1 7d 48 f5 c1    	vpmaddwd %zmm1,%zmm0,%zmm0
   125cd:	62 f1 7d 48 fe c2    	vpaddd %zmm2,%zmm0,%zmm0
   125d3:	62 f1 fd 48 6f d0    	vmovdqa64 %zmm0,%zmm2
   125d9:	62 f1 fd 48 7f 44 24 	vmovdqa64 %zmm0,0x600(%rsp)
   125e0:	18 
   125e1:	48 81 fa 00 01 00 00 	cmp    $0x100,%rdx
   125e8:	0f 85 8a fd ff ff    	jne    12378 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x968>
   125ee:	8b 84 24 b8 01 00 00 	mov    0x1b8(%rsp),%eax
   125f5:	2b 84 24 54 01 00 00 	sub    0x154(%rsp),%eax
   125fc:	89 84 24 10 01 00 00 	mov    %eax,0x110(%rsp)
   12603:	83 f8 0f             	cmp    $0xf,%eax
   12606:	0f 8e 68 04 00 00    	jle    12a74 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1064>
   1260c:	be ff ff ff ff       	mov    $0xffffffff,%esi
   12611:	b8 ff ff 00 00       	mov    $0xffff,%eax
   12616:	c7 84 24 10 01 00 00 	movl   $0x10,0x110(%rsp)
   1261d:	10 00 00 00 
   12621:	66 89 b4 24 36 01 00 	mov    %si,0x136(%rsp)
   12628:	00 
   12629:	48 8b 9c 24 b8 00 00 	mov    0xb8(%rsp),%rbx
   12630:	00 
   12631:	c5 f8 92 d0          	kmovw  %eax,%k2
   12635:	48 8b 94 24 88 00 00 	mov    0x88(%rsp),%rdx
   1263c:	00 
   1263d:	c5 c9 ef f6          	vpxor  %xmm6,%xmm6,%xmm6
   12641:	48 8b 84 24 90 00 00 	mov    0x90(%rsp),%rax
   12648:	00 
   12649:	48 03 53 38          	add    0x38(%rbx),%rdx
   1264d:	62 f1 7e 4a 6f 32    	vmovdqu32 (%rdx),%zmm6{%k2}
   12653:	48 89 84 24 88 01 00 	mov    %rax,0x188(%rsp)
   1265a:	00 
   1265b:	48 c7 84 24 68 01 00 	movq   $0x0,0x168(%rsp)
   12662:	00 00 00 00 00 
   12667:	62 f1 7d 48 7f 74 24 	vmovdqa32 %zmm6,0xc0(%rsp)
   1266e:	03 
   1266f:	eb 12                	jmp    12683 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc73>
   12671:	48 83 84 24 68 01 00 	addq   $0x1,0x168(%rsp)
   12678:	00 01 
   1267a:	48 83 84 24 88 01 00 	addq   $0x18,0x188(%rsp)
   12681:	00 18 
   12683:	8b b4 24 68 01 00 00 	mov    0x168(%rsp),%esi
   1268a:	39 b4 24 40 01 00 00 	cmp    %esi,0x140(%rsp)
   12691:	0f 8e 66 03 00 00    	jle    129fd <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfed>
   12697:	48 8b bc 24 68 01 00 	mov    0x168(%rsp),%rdi
   1269e:	00 
   1269f:	48 63 b4 24 44 01 00 	movslq 0x144(%rsp),%rsi
   126a6:	00 
   126a7:	62 f1 7d 48 6f 7c 24 	vmovdqa32 0xc0(%rsp),%zmm7
   126ae:	03 
   126af:	48 89 f8             	mov    %rdi,%rax
   126b2:	48 89 b4 24 60 01 00 	mov    %rsi,0x160(%rsp)
   126b9:	00 
   126ba:	48 c1 e0 06          	shl    $0x6,%rax
   126be:	62 f1 75 48 72 74 04 	vpslld $0x1,0x240(%rsp,%rax,1),%zmm1
   126c5:	09 01 
   126c7:	48 8b 84 24 28 01 00 	mov    0x128(%rsp),%rax
   126ce:	00 
   126cf:	62 f1 45 58 fe 04 b8 	vpaddd (%rax,%rdi,4){1to16},%zmm7,%zmm0
   126d6:	48 8b 84 24 88 01 00 	mov    0x188(%rsp),%rax
   126dd:	00 
   126de:	62 f1 7d 48 fa c1    	vpsubd %zmm1,%zmm0,%zmm0
   126e4:	c5 fa 10 0d 98 7b 01 	vmovss 0x17b98(%rip),%xmm1        # 2a284 <_fini+0x294>
   126eb:	00 
   126ec:	48 8b 10             	mov    (%rax),%rdx
   126ef:	48 8b 40 08          	mov    0x8(%rax),%rax
   126f3:	62 f1 7c 48 5b c0    	vcvtdq2ps %zmm0,%zmm0
   126f9:	48 89 84 24 b8 01 00 	mov    %rax,0x1b8(%rsp)
   12700:	00 
   12701:	48 29 d0             	sub    %rdx,%rax
   12704:	48 c1 f8 03          	sar    $0x3,%rax
   12708:	48 39 c6             	cmp    %rax,%rsi
   1270b:	75 04                	jne    12711 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xd01>
   1270d:	c5 fa 10 0a          	vmovss (%rdx),%xmm1
   12711:	c5 f8 90 8c 24 36 01 	kmovw  0x136(%rsp),%k1
   12718:	00 00 
   1271a:	62 f2 7d 48 18 c9    	vbroadcastss %xmm1,%zmm1
   12720:	62 f1 7c 49 c2 c1 12 	vcmple_oqps %zmm1,%zmm0,%k0{%k1}
   12727:	c5 f8 93 c0          	kmovw  %k0,%eax
   1272b:	89 84 24 78 01 00 00 	mov    %eax,0x178(%rsp)
   12732:	85 c0                	test   %eax,%eax
   12734:	0f 84 37 ff ff ff    	je     12671 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   1273a:	48 63 b4 24 10 01 00 	movslq 0x110(%rsp),%rsi
   12741:	00 
   12742:	48 8d bc 24 c8 01 00 	lea    0x1c8(%rsp),%rdi
   12749:	00 
   1274a:	48 c7 84 24 b8 01 00 	movq   $0x0,0x1b8(%rsp)
   12751:	00 00 00 00 00 
   12756:	48 89 bc 24 38 01 00 	mov    %rdi,0x138(%rsp)
   1275d:	00 
   1275e:	48 89 b4 24 70 01 00 	mov    %rsi,0x170(%rsp)
   12765:	00 
   12766:	62 f1 7c 48 29 44 24 	vmovaps %zmm0,0x200(%rsp)
   1276d:	08 
   1276e:	85 f6                	test   %esi,%esi
   12770:	0f 8e fb fe ff ff    	jle    12671 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   12776:	66 2e 0f 1f 84 00 00 	cs nopw 0x0(%rax,%rax,1)
   1277d:	00 00 00 
   12780:	8b 84 24 78 01 00 00 	mov    0x178(%rsp),%eax
   12787:	48 8b bc 24 b8 01 00 	mov    0x1b8(%rsp),%rdi
   1278e:	00 
   1278f:	0f a3 f8             	bt     %edi,%eax
   12792:	0f 83 05 01 00 00    	jae    1289d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   12798:	48 8b 9c 24 88 01 00 	mov    0x188(%rsp),%rbx
   1279f:	00 
   127a0:	8b 84 24 54 01 00 00 	mov    0x154(%rsp),%eax
   127a7:	c5 fa 10 84 bc 00 02 	vmovss 0x200(%rsp,%rdi,4),%xmm0
   127ae:	00 00 
   127b0:	48 8b 73 08          	mov    0x8(%rbx),%rsi
   127b4:	01 f8                	add    %edi,%eax
   127b6:	4c 8b 33             	mov    (%rbx),%r14
   127b9:	89 84 24 cc 01 00 00 	mov    %eax,0x1cc(%rsp)
   127c0:	c5 fa 11 84 24 c8 01 	vmovss %xmm0,0x1c8(%rsp)
   127c7:	00 00 
   127c9:	48 89 f0             	mov    %rsi,%rax
   127cc:	4c 29 f0             	sub    %r14,%rax
   127cf:	48 c1 f8 03          	sar    $0x3,%rax
   127d3:	48 39 84 24 60 01 00 	cmp    %rax,0x160(%rsp)
   127da:	00 
   127db:	0f 86 e0 00 00 00    	jbe    128c1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xeb1>
   127e1:	48 3b 73 10          	cmp    0x10(%rbx),%rsi
   127e5:	0f 84 f3 01 00 00    	je     129de <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfce>
   127eb:	48 8b 84 24 c8 01 00 	mov    0x1c8(%rsp),%rax
   127f2:	00 
   127f3:	48 83 c6 08          	add    $0x8,%rsi
   127f7:	48 89 46 f8          	mov    %rax,-0x8(%rsi)
   127fb:	48 89 73 08          	mov    %rsi,0x8(%rbx)
   127ff:	c5 fa 10 46 f8       	vmovss -0x8(%rsi),%xmm0
   12804:	8b 56 fc             	mov    -0x4(%rsi),%edx
   12807:	4c 29 f6             	sub    %r14,%rsi
   1280a:	48 89 f0             	mov    %rsi,%rax
   1280d:	48 c1 f8 03          	sar    $0x3,%rax
   12811:	89 94 24 d4 01 00 00 	mov    %edx,0x1d4(%rsp)
   12818:	c5 fa 11 84 24 d0 01 	vmovss %xmm0,0x1d0(%rsp)
   1281f:	00 00 
   12821:	4c 8d 60 ff          	lea    -0x1(%rax),%r12
   12825:	48 83 e8 02          	sub    $0x2,%rax
   12829:	48 89 c3             	mov    %rax,%rbx
   1282c:	48 c1 eb 3f          	shr    $0x3f,%rbx
   12830:	48 01 c3             	add    %rax,%rbx
   12833:	48 d1 fb             	sar    %rbx
   12836:	4d 85 e4             	test   %r12,%r12
   12839:	0f 8e 2b 02 00 00    	jle    12a6a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x105a>
   1283f:	4c 8d bc 24 d0 01 00 	lea    0x1d0(%rsp),%r15
   12846:	00 
   12847:	c5 f8 77             	vzeroupper 
   1284a:	eb 2b                	jmp    12877 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe67>
   1284c:	0f 1f 40 00          	nopl   0x0(%rax)
   12850:	49 8b 55 00          	mov    0x0(%r13),%rdx
   12854:	49 89 dc             	mov    %rbx,%r12
   12857:	48 89 10             	mov    %rdx,(%rax)
   1285a:	48 8d 53 ff          	lea    -0x1(%rbx),%rdx
   1285e:	48 89 d0             	mov    %rdx,%rax
   12861:	48 c1 e8 3f          	shr    $0x3f,%rax
   12865:	48 01 d0             	add    %rdx,%rax
   12868:	48 d1 f8             	sar    %rax
   1286b:	48 85 db             	test   %rbx,%rbx
   1286e:	0f 8e 4f 01 00 00    	jle    129c3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfb3>
   12874:	48 89 c3             	mov    %rax,%rbx
   12877:	4d 8d 2c de          	lea    (%r14,%rbx,8),%r13
   1287b:	4c 89 fe             	mov    %r15,%rsi
   1287e:	4c 89 ef             	mov    %r13,%rdi
   12881:	e8 fa 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   12886:	41 89 c0             	mov    %eax,%r8d
   12889:	4b 8d 04 e6          	lea    (%r14,%r12,8),%rax
   1288d:	45 84 c0             	test   %r8b,%r8b
   12890:	75 be                	jne    12850 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe40>
   12892:	48 8b 94 24 d0 01 00 	mov    0x1d0(%rsp),%rdx
   12899:	00 
   1289a:	48 89 10             	mov    %rdx,(%rax)
   1289d:	48 83 84 24 b8 01 00 	addq   $0x1,0x1b8(%rsp)
   128a4:	00 01 
   128a6:	48 8b 84 24 b8 01 00 	mov    0x1b8(%rsp),%rax
   128ad:	00 
   128ae:	48 39 84 24 70 01 00 	cmp    %rax,0x170(%rsp)
   128b5:	00 
   128b6:	0f 85 c4 fe ff ff    	jne    12780 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xd70>
   128bc:	e9 b0 fd ff ff       	jmp    12671 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   128c1:	48 8b bc 24 38 01 00 	mov    0x138(%rsp),%rdi
   128c8:	00 
   128c9:	4c 89 f6             	mov    %r14,%rsi
   128cc:	c5 f8 77             	vzeroupper 
   128cf:	e8 ac 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   128d4:	84 c0                	test   %al,%al
   128d6:	74 c5                	je     1289d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   128d8:	48 8b b4 24 88 01 00 	mov    0x188(%rsp),%rsi
   128df:	00 
   128e0:	48 8b 84 24 c8 01 00 	mov    0x1c8(%rsp),%rax
   128e7:	00 
   128e8:	48 8b 7e 08          	mov    0x8(%rsi),%rdi
   128ec:	48 89 84 24 d8 01 00 	mov    %rax,0x1d8(%rsp)
   128f3:	00 
   128f4:	48 8b 06             	mov    (%rsi),%rax
   128f7:	48 89 f9             	mov    %rdi,%rcx
   128fa:	48 89 bc 24 80 01 00 	mov    %rdi,0x180(%rsp)
   12901:	00 
   12902:	48 29 c1             	sub    %rax,%rcx
   12905:	48 89 ca             	mov    %rcx,%rdx
   12908:	48 c1 fa 03          	sar    $0x3,%rdx
   1290c:	48 83 f9 08          	cmp    $0x8,%rcx
   12910:	0f 86 80 01 00 00    	jbe    12a96 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1086>
   12916:	41 bd 01 00 00 00    	mov    $0x1,%r13d
   1291c:	45 31 ff             	xor    %r15d,%r15d
   1291f:	eb 5e                	jmp    1297f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf6f>
   12921:	0f 1f 80 00 00 00 00 	nopl   0x0(%rax)
   12928:	4d 89 ec             	mov    %r13,%r12
   1292b:	48 8b bc 24 58 01 00 	mov    0x158(%rsp),%rdi
   12932:	00 
   12933:	48 8d 34 18          	lea    (%rax,%rbx,1),%rsi
   12937:	e8 44 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   1293c:	48 8b bc 24 88 01 00 	mov    0x188(%rsp),%rdi
   12943:	00 
   12944:	41 89 c0             	mov    %eax,%r8d
   12947:	48 8b 07             	mov    (%rdi),%rax
   1294a:	4a 8d 14 f8          	lea    (%rax,%r15,8),%rdx
   1294e:	45 84 c0             	test   %r8b,%r8b
   12951:	74 7b                	je     129ce <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfbe>
   12953:	48 01 c3             	add    %rax,%rbx
   12956:	48 8b 77 08          	mov    0x8(%rdi),%rsi
   1295a:	4f 8d 6c 24 01       	lea    0x1(%r12,%r12,1),%r13
   1295f:	48 8b 0b             	mov    (%rbx),%rcx
   12962:	48 89 b4 24 80 01 00 	mov    %rsi,0x180(%rsp)
   12969:	00 
   1296a:	48 89 0a             	mov    %rcx,(%rdx)
   1296d:	48 89 f2             	mov    %rsi,%rdx
   12970:	48 29 c2             	sub    %rax,%rdx
   12973:	48 c1 fa 03          	sar    $0x3,%rdx
   12977:	4c 39 ea             	cmp    %r13,%rdx
   1297a:	76 4f                	jbe    129cb <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfbb>
   1297c:	4d 89 e7             	mov    %r12,%r15
   1297f:	4d 8d 77 01          	lea    0x1(%r15),%r14
   12983:	4a 8d 1c ed 00 00 00 	lea    0x0(,%r13,8),%rbx
   1298a:	00 
   1298b:	4f 8d 24 36          	lea    (%r14,%r14,1),%r12
   1298f:	49 39 d4             	cmp    %rdx,%r12
   12992:	73 94                	jae    12928 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf18>
   12994:	49 c1 e6 04          	shl    $0x4,%r14
   12998:	48 8d 3c 18          	lea    (%rax,%rbx,1),%rdi
   1299c:	4a 8d 34 30          	lea    (%rax,%r14,1),%rsi
   129a0:	e8 db 0a ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   129a5:	41 89 c0             	mov    %eax,%r8d
   129a8:	48 8b 84 24 88 01 00 	mov    0x188(%rsp),%rax
   129af:	00 
   129b0:	45 84 c0             	test   %r8b,%r8b
   129b3:	48 8b 00             	mov    (%rax),%rax
   129b6:	49 0f 45 de          	cmovne %r14,%rbx
   129ba:	4d 0f 44 e5          	cmove  %r13,%r12
   129be:	e9 68 ff ff ff       	jmp    1292b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf1b>
   129c3:	4c 89 e8             	mov    %r13,%rax
   129c6:	e9 c7 fe ff ff       	jmp    12892 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe82>
   129cb:	48 89 da             	mov    %rbx,%rdx
   129ce:	48 8b 84 24 d8 01 00 	mov    0x1d8(%rsp),%rax
   129d5:	00 
   129d6:	48 89 02             	mov    %rax,(%rdx)
   129d9:	e9 bf fe ff ff       	jmp    1289d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   129de:	48 8b 94 24 38 01 00 	mov    0x138(%rsp),%rdx
   129e5:	00 
   129e6:	48 89 df             	mov    %rbx,%rdi
   129e9:	c5 f8 77             	vzeroupper 
   129ec:	e8 4f 0d ff ff       	call   3740 <void std::vector<Hit, std::allocator<Hit> >::_M_realloc_insert<Hit const&>(__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, Hit const&)@plt>
   129f1:	4c 8b 33             	mov    (%rbx),%r14
   129f4:	48 8b 73 08          	mov    0x8(%rbx),%rsi
   129f8:	e9 02 fe ff ff       	jmp    127ff <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xdef>
   129fd:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   12a04:	00 
   12a05:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   12a0c:	83 84 24 54 01 00 00 	addl   $0x10,0x154(%rsp)
   12a13:	10 
   12a14:	8b b4 24 54 01 00 00 	mov    0x154(%rsp),%esi
   12a1b:	8b 00                	mov    (%rax),%eax
   12a1d:	83 84 24 b0 01 00 00 	addl   $0x10,0x1b0(%rsp)
   12a24:	10 
   12a25:	48 83 84 24 88 00 00 	addq   $0x40,0x88(%rsp)
   12a2c:	00 40 
   12a2e:	39 f8                	cmp    %edi,%eax
   12a30:	0f 4e f8             	cmovle %eax,%edi
   12a33:	39 fe                	cmp    %edi,%esi
   12a35:	0f 8c f3 f7 ff ff    	jl     1222e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x81e>
   12a3b:	83 84 24 50 01 00 00 	addl   $0x10,0x150(%rsp)
   12a42:	10 
   12a43:	8b 9c 24 50 01 00 00 	mov    0x150(%rsp),%ebx
   12a4a:	39 5c 24 74          	cmp    %ebx,0x74(%rsp)
   12a4e:	74 59                	je     12aa9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   12a50:	48 81 84 24 90 00 00 	addq   $0x180,0x90(%rsp)
   12a57:	00 80 01 00 00 
   12a5c:	48 83 84 24 28 01 00 	addq   $0x40,0x128(%rsp)
   12a63:	00 40 
   12a65:	e9 e3 f4 ff ff       	jmp    11f4d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x53d>
   12a6a:	49 8d 44 36 f8       	lea    -0x8(%r14,%rsi,1),%rax
   12a6f:	e9 1e fe ff ff       	jmp    12892 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe82>
   12a74:	0f b6 8c 24 10 01 00 	movzbl 0x110(%rsp),%ecx
   12a7b:	00 
   12a7c:	b8 01 00 00 00       	mov    $0x1,%eax
   12a81:	d3 e0                	shl    %cl,%eax
   12a83:	83 e8 01             	sub    $0x1,%eax
   12a86:	66 89 84 24 36 01 00 	mov    %ax,0x136(%rsp)
   12a8d:	00 
   12a8e:	0f b7 c0             	movzwl %ax,%eax
   12a91:	e9 93 fb ff ff       	jmp    12629 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc19>
   12a96:	48 89 c2             	mov    %rax,%rdx
   12a99:	48 8b 84 24 d8 01 00 	mov    0x1d8(%rsp),%rax
   12aa0:	00 
   12aa1:	48 89 02             	mov    %rax,(%rdx)
   12aa4:	e9 f4 fd ff ff       	jmp    1289d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   12aa9:	48 8b 7c 24 68       	mov    0x68(%rsp),%rdi
   12aae:	48 01 bc 24 80 00 00 	add    %rdi,0x80(%rsp)
   12ab5:	00 
   12ab6:	3b 84 24 04 01 00 00 	cmp    0x104(%rsp),%eax
   12abd:	0f 8f 16 f4 ff ff    	jg     11ed9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x4c9>
   12ac3:	8b 94 24 14 01 00 00 	mov    0x114(%rsp),%edx
   12aca:	85 d2                	test   %edx,%edx
   12acc:	0f 8e ed 03 00 00    	jle    12ebf <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14af>
   12ad2:	48 63 84 24 44 01 00 	movslq 0x144(%rsp),%rax
   12ad9:	00 
   12ada:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   12ae1:	00 
   12ae2:	45 31 e4             	xor    %r12d,%r12d
   12ae5:	4c 8b b4 24 a0 00 00 	mov    0xa0(%rsp),%r14
   12aec:	00 
   12aed:	4c 8b bc 24 98 00 00 	mov    0x98(%rsp),%r15
   12af4:	00 
   12af5:	48 89 c6             	mov    %rax,%rsi
   12af8:	48 89 84 24 a0 01 00 	mov    %rax,0x1a0(%rsp)
   12aff:	00 
   12b00:	48 c1 e0 02          	shl    $0x2,%rax
   12b04:	49 89 dd             	mov    %rbx,%r13
   12b07:	48 89 84 24 b0 01 00 	mov    %rax,0x1b0(%rsp)
   12b0e:	00 
   12b0f:	8b 84 24 14 01 00 00 	mov    0x114(%rsp),%eax
   12b16:	48 8d 04 40          	lea    (%rax,%rax,2),%rax
   12b1a:	48 8d 04 c3          	lea    (%rbx,%rax,8),%rax
   12b1e:	8d 5e ff             	lea    -0x1(%rsi),%ebx
   12b21:	48 89 84 24 80 01 00 	mov    %rax,0x180(%rsp)
   12b28:	00 
   12b29:	89 f0                	mov    %esi,%eax
   12b2b:	48 8d 3c c5 fc ff ff 	lea    -0x4(,%rax,8),%rdi
   12b32:	ff 
   12b33:	48 8d 0c 85 00 00 00 	lea    0x0(,%rax,4),%rcx
   12b3a:	00 
   12b3b:	48 c1 e0 03          	shl    $0x3,%rax
   12b3f:	48 89 84 24 70 01 00 	mov    %rax,0x170(%rsp)
   12b46:	00 
   12b47:	89 d8                	mov    %ebx,%eax
   12b49:	c1 e8 04             	shr    $0x4,%eax
   12b4c:	48 89 bc 24 68 01 00 	mov    %rdi,0x168(%rsp)
   12b53:	00 
   12b54:	83 e8 01             	sub    $0x1,%eax
   12b57:	48 89 8c 24 78 01 00 	mov    %rcx,0x178(%rsp)
   12b5e:	00 
   12b5f:	48 83 c0 01          	add    $0x1,%rax
   12b63:	48 c1 e0 06          	shl    $0x6,%rax
   12b67:	48 89 84 24 88 01 00 	mov    %rax,0x188(%rsp)
   12b6e:	00 
   12b6f:	89 d8                	mov    %ebx,%eax
   12b71:	83 e0 f0             	and    $0xfffffff0,%eax
   12b74:	89 84 24 a8 01 00 00 	mov    %eax,0x1a8(%rsp)
   12b7b:	49 8b 45 08          	mov    0x8(%r13),%rax
   12b7f:	49 8b 75 00          	mov    0x0(%r13),%rsi
   12b83:	48 89 c2             	mov    %rax,%rdx
   12b86:	48 83 e8 08          	sub    $0x8,%rax
   12b8a:	48 89 b4 24 98 01 00 	mov    %rsi,0x198(%rsp)
   12b91:	00 
   12b92:	48 29 f2             	sub    %rsi,%rdx
   12b95:	48 89 84 24 b8 01 00 	mov    %rax,0x1b8(%rsp)
   12b9c:	00 
   12b9d:	48 83 fa 08          	cmp    $0x8,%rdx
   12ba1:	7e 53                	jle    12bf6 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x11e6>
   12ba3:	c5 f8 77             	vzeroupper 
   12ba6:	48 8b bc 24 98 01 00 	mov    0x198(%rsp),%rdi
   12bad:	00 
   12bae:	48 8b b4 24 b8 01 00 	mov    0x1b8(%rsp),%rsi
   12bb5:	00 
   12bb6:	4c 8b 05 2b a4 01 00 	mov    0x1a42b(%rip),%r8        # 2cfe8 <less_hit(Hit const&, Hit const&)@@Base+0x282a8>
   12bbd:	48 8b 07             	mov    (%rdi),%rax
   12bc0:	48 8b 0e             	mov    (%rsi),%rcx
   12bc3:	48 89 06             	mov    %rax,(%rsi)
   12bc6:	48 89 f0             	mov    %rsi,%rax
   12bc9:	31 f6                	xor    %esi,%esi
   12bcb:	48 29 f8             	sub    %rdi,%rax
   12bce:	48 89 c2             	mov    %rax,%rdx
   12bd1:	48 89 84 24 90 01 00 	mov    %rax,0x190(%rsp)
   12bd8:	00 
   12bd9:	48 c1 fa 03          	sar    $0x3,%rdx
   12bdd:	e8 4e 0a ff ff       	call   3630 <void std::__adjust_heap<__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, long, Hit, __gnu_cxx::__ops::_Iter_comp_iter<bool (*)(Hit const&, Hit const&)> >(__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, long, long, Hit, __gnu_cxx::__ops::_Iter_comp_iter<bool (*)(Hit const&, Hit const&)>)@plt>
   12be2:	48 83 ac 24 b8 01 00 	subq   $0x8,0x1b8(%rsp)
   12be9:	00 08 
   12beb:	48 83 bc 24 90 01 00 	cmpq   $0x8,0x190(%rsp)
   12bf2:	00 08 
   12bf4:	7f b0                	jg     12ba6 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1196>
   12bf6:	8b 84 24 44 01 00 00 	mov    0x144(%rsp),%eax
   12bfd:	85 c0                	test   %eax,%eax
   12bff:	0f 8e 90 02 00 00    	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12c05:	49 8b 55 00          	mov    0x0(%r13),%rdx
   12c09:	48 8b b4 24 78 01 00 	mov    0x178(%rsp),%rsi
   12c10:	00 
   12c11:	48 8b bc 24 70 01 00 	mov    0x170(%rsp),%rdi
   12c18:	00 
   12c19:	49 8d 0c 37          	lea    (%r15,%rsi,1),%rcx
   12c1d:	48 8d 42 04          	lea    0x4(%rdx),%rax
   12c21:	48 39 c1             	cmp    %rax,%rcx
   12c24:	48 8d 0c 3a          	lea    (%rdx,%rdi,1),%rcx
   12c28:	0f 96 c0             	setbe  %al
   12c2b:	49 39 cf             	cmp    %rcx,%r15
   12c2e:	0f 93 c1             	setae  %cl
   12c31:	09 c8                	or     %ecx,%eax
   12c33:	49 8d 0c 36          	lea    (%r14,%rsi,1),%rcx
   12c37:	48 8b b4 24 68 01 00 	mov    0x168(%rsp),%rsi
   12c3e:	00 
   12c3f:	48 39 ca             	cmp    %rcx,%rdx
   12c42:	0f 93 c1             	setae  %cl
   12c45:	48 01 d6             	add    %rdx,%rsi
   12c48:	49 39 f6             	cmp    %rsi,%r14
   12c4b:	40 0f 93 c6          	setae  %sil
   12c4f:	09 f1                	or     %esi,%ecx
   12c51:	21 c8                	and    %ecx,%eax
   12c53:	83 fb 07             	cmp    $0x7,%ebx
   12c56:	0f 97 c1             	seta   %cl
   12c59:	84 c8                	test   %cl,%al
   12c5b:	0f 84 4b 03 00 00    	je     12fac <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x159c>
   12c61:	49 8d 4e 04          	lea    0x4(%r14),%rcx
   12c65:	4c 89 f8             	mov    %r15,%rax
   12c68:	48 29 c8             	sub    %rcx,%rax
   12c6b:	48 83 f8 38          	cmp    $0x38,%rax
   12c6f:	0f 86 37 03 00 00    	jbe    12fac <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x159c>
   12c75:	83 fb 0f             	cmp    $0xf,%ebx
   12c78:	0f 86 cd 03 00 00    	jbe    1304b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x163b>
   12c7e:	31 c0                	xor    %eax,%eax
   12c80:	62 f1 7c 48 10 04 42 	vmovups (%rdx,%rax,2),%zmm0
   12c87:	62 f1 7d 48 6f 25 6f 	vmovdqa32 0x1756f(%rip),%zmm4        # 2a200 <_fini+0x210>
   12c8e:	75 01 00 
   12c91:	62 f2 5d 48 7f 44 42 	vpermt2ps 0x40(%rdx,%rax,2),%zmm4,%zmm0
   12c98:	01 
   12c99:	62 d1 7c 48 11 04 06 	vmovups %zmm0,(%r14,%rax,1)
   12ca0:	62 f1 7e 48 6f 84 42 	vmovdqu32 0x4(%rdx,%rax,2),%zmm0
   12ca7:	04 00 00 00 
   12cab:	62 f2 5d 48 7e 84 42 	vpermt2d 0x44(%rdx,%rax,2),%zmm4,%zmm0
   12cb2:	44 00 00 00 
   12cb6:	62 d1 7e 48 7f 04 07 	vmovdqu32 %zmm0,(%r15,%rax,1)
   12cbd:	48 83 c0 40          	add    $0x40,%rax
   12cc1:	48 39 84 24 88 01 00 	cmp    %rax,0x188(%rsp)
   12cc8:	00 
   12cc9:	75 b5                	jne    12c80 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1270>
   12ccb:	8b b4 24 a8 01 00 00 	mov    0x1a8(%rsp),%esi
   12cd2:	89 d9                	mov    %ebx,%ecx
   12cd4:	29 f1                	sub    %esi,%ecx
   12cd6:	89 f0                	mov    %esi,%eax
   12cd8:	83 f9 07             	cmp    $0x7,%ecx
   12cdb:	0f 86 53 03 00 00    	jbe    13034 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1624>
   12ce1:	48 8d 3c c5 00 00 00 	lea    0x0(,%rax,8),%rdi
   12ce8:	00 
   12ce9:	4c 8b 9c 24 a0 00 00 	mov    0xa0(%rsp),%r11
   12cf0:	00 
   12cf1:	4c 01 e0             	add    %r12,%rax
   12cf4:	4c 8d 04 3a          	lea    (%rdx,%rdi,1),%r8
   12cf8:	48 8d 7c 3a 04       	lea    0x4(%rdx,%rdi,1),%rdi
   12cfd:	c4 c1 7c 10 30       	vmovups (%r8),%ymm6
   12d02:	c4 c1 4c c6 40 20 88 	vshufps $0x88,0x20(%r8),%ymm6,%ymm0
   12d09:	c4 e3 7d 06 c8 03    	vperm2f128 $0x3,%ymm0,%ymm0,%ymm1
   12d0f:	c5 fc c6 d1 44       	vshufps $0x44,%ymm1,%ymm0,%ymm2
   12d14:	c5 fc c6 c9 ee       	vshufps $0xee,%ymm1,%ymm0,%ymm1
   12d19:	c4 e3 6d 18 c1 01    	vinsertf128 $0x1,%xmm1,%ymm2,%ymm0
   12d1f:	c5 fe 6f 57 20       	vmovdqu 0x20(%rdi),%ymm2
   12d24:	c4 c1 7c 11 04 83    	vmovups %ymm0,(%r11,%rax,4)
   12d2a:	c5 fe 6f 07          	vmovdqu (%rdi),%ymm0
   12d2e:	48 8b bc 24 98 00 00 	mov    0x98(%rsp),%rdi
   12d35:	00 
   12d36:	c4 e3 7d 46 ca 20    	vperm2i128 $0x20,%ymm2,%ymm0,%ymm1
   12d3c:	c4 e3 7d 46 c2 31    	vperm2i128 $0x31,%ymm2,%ymm0,%ymm0
   12d42:	49 89 f9             	mov    %rdi,%r9
   12d45:	c5 fd 70 c9 d8       	vpshufd $0xd8,%ymm1,%ymm1
   12d4a:	c5 fd 70 c0 d8       	vpshufd $0xd8,%ymm0,%ymm0
   12d4f:	c5 f5 6c c0          	vpunpcklqdq %ymm0,%ymm1,%ymm0
   12d53:	c5 fe 7f 04 87       	vmovdqu %ymm0,(%rdi,%rax,4)
   12d58:	89 c8                	mov    %ecx,%eax
   12d5a:	83 e0 f8             	and    $0xfffffff8,%eax
   12d5d:	01 f0                	add    %esi,%eax
   12d5f:	48 63 f0             	movslq %eax,%rsi
   12d62:	44 8b 94 24 44 01 00 	mov    0x144(%rsp),%r10d
   12d69:	00 
   12d6a:	48 8d 0c f5 00 00 00 	lea    0x0(,%rsi,8),%rcx
   12d71:	00 
   12d72:	4c 01 e6             	add    %r12,%rsi
   12d75:	48 8d 3c 0a          	lea    (%rdx,%rcx,1),%rdi
   12d79:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12d7d:	8b 7f 04             	mov    0x4(%rdi),%edi
   12d80:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12d86:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12d8a:	8d 70 01             	lea    0x1(%rax),%esi
   12d8d:	41 39 f2             	cmp    %esi,%r10d
   12d90:	0f 8e ff 00 00 00    	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12d96:	48 8d 7c 0a 08       	lea    0x8(%rdx,%rcx,1),%rdi
   12d9b:	48 63 f6             	movslq %esi,%rsi
   12d9e:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12da2:	8b 7f 04             	mov    0x4(%rdi),%edi
   12da5:	4c 01 e6             	add    %r12,%rsi
   12da8:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12dae:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12db2:	8d 70 02             	lea    0x2(%rax),%esi
   12db5:	44 39 d6             	cmp    %r10d,%esi
   12db8:	0f 8d d7 00 00 00    	jge    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12dbe:	48 8d 7c 0a 10       	lea    0x10(%rdx,%rcx,1),%rdi
   12dc3:	48 63 f6             	movslq %esi,%rsi
   12dc6:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12dca:	8b 7f 04             	mov    0x4(%rdi),%edi
   12dcd:	4c 01 e6             	add    %r12,%rsi
   12dd0:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12dd6:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12dda:	8d 70 03             	lea    0x3(%rax),%esi
   12ddd:	41 39 f2             	cmp    %esi,%r10d
   12de0:	0f 8e af 00 00 00    	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12de6:	48 8d 7c 0a 18       	lea    0x18(%rdx,%rcx,1),%rdi
   12deb:	48 63 f6             	movslq %esi,%rsi
   12dee:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12df2:	8b 7f 04             	mov    0x4(%rdi),%edi
   12df5:	4c 01 e6             	add    %r12,%rsi
   12df8:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12dfe:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e02:	8d 70 04             	lea    0x4(%rax),%esi
   12e05:	41 39 f2             	cmp    %esi,%r10d
   12e08:	0f 8e 87 00 00 00    	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e0e:	48 8d 7c 0a 20       	lea    0x20(%rdx,%rcx,1),%rdi
   12e13:	48 63 f6             	movslq %esi,%rsi
   12e16:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e1a:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e1d:	4c 01 e6             	add    %r12,%rsi
   12e20:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e26:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e2a:	8d 70 05             	lea    0x5(%rax),%esi
   12e2d:	41 39 f2             	cmp    %esi,%r10d
   12e30:	7e 63                	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e32:	48 8d 7c 0a 28       	lea    0x28(%rdx,%rcx,1),%rdi
   12e37:	48 63 f6             	movslq %esi,%rsi
   12e3a:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e3e:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e41:	4c 01 e6             	add    %r12,%rsi
   12e44:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e4a:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e4e:	8d 70 06             	lea    0x6(%rax),%esi
   12e51:	41 39 f2             	cmp    %esi,%r10d
   12e54:	7e 3f                	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e56:	48 8d 7c 0a 30       	lea    0x30(%rdx,%rcx,1),%rdi
   12e5b:	48 63 f6             	movslq %esi,%rsi
   12e5e:	83 c0 07             	add    $0x7,%eax
   12e61:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e65:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e68:	4c 01 e6             	add    %r12,%rsi
   12e6b:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e71:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e75:	41 39 c2             	cmp    %eax,%r10d
   12e78:	7e 1b                	jle    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e7a:	48 8d 54 0a 38       	lea    0x38(%rdx,%rcx,1),%rdx
   12e7f:	48 98                	cltq   
   12e81:	c5 fa 10 02          	vmovss (%rdx),%xmm0
   12e85:	8b 52 04             	mov    0x4(%rdx),%edx
   12e88:	4c 01 e0             	add    %r12,%rax
   12e8b:	c4 c1 7a 11 04 83    	vmovss %xmm0,(%r11,%rax,4)
   12e91:	41 89 14 81          	mov    %edx,(%r9,%rax,4)
   12e95:	49 83 c5 18          	add    $0x18,%r13
   12e99:	4c 03 a4 24 a0 01 00 	add    0x1a0(%rsp),%r12
   12ea0:	00 
   12ea1:	4c 03 b4 24 b0 01 00 	add    0x1b0(%rsp),%r14
   12ea8:	00 
   12ea9:	4c 03 bc 24 b0 01 00 	add    0x1b0(%rsp),%r15
   12eb0:	00 
   12eb1:	4c 39 ac 24 80 01 00 	cmp    %r13,0x180(%rsp)
   12eb8:	00 
   12eb9:	0f 85 bc fc ff ff    	jne    12b7b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x116b>
   12ebf:	48 8b 84 24 48 01 00 	mov    0x148(%rsp),%rax
   12ec6:	00 
   12ec7:	48 89 c3             	mov    %rax,%rbx
   12eca:	48 39 84 24 20 01 00 	cmp    %rax,0x120(%rsp)
   12ed1:	00 
   12ed2:	0f 84 a9 01 00 00    	je     13081 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1671>
   12ed8:	c5 f8 77             	vzeroupper 
   12edb:	48 8b 3b             	mov    (%rbx),%rdi
   12ede:	48 85 ff             	test   %rdi,%rdi
   12ee1:	0f 84 9f 00 00 00    	je     12f86 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1576>
   12ee7:	48 8b 73 10          	mov    0x10(%rbx),%rsi
   12eeb:	48 83 c3 18          	add    $0x18,%rbx
   12eef:	48 29 fe             	sub    %rdi,%rsi
   12ef2:	e8 69 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12ef7:	48 39 9c 24 20 01 00 	cmp    %rbx,0x120(%rsp)
   12efe:	00 
   12eff:	75 da                	jne    12edb <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14cb>
   12f01:	48 83 bc 24 48 01 00 	cmpq   $0x0,0x148(%rsp)
   12f08:	00 00 
   12f0a:	74 18                	je     12f24 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1514>
   12f0c:	48 8b b4 24 20 01 00 	mov    0x120(%rsp),%rsi
   12f13:	00 
   12f14:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   12f1b:	00 
   12f1c:	48 29 fe             	sub    %rdi,%rsi
   12f1f:	e8 3c 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f24:	48 8b bc 24 18 01 00 	mov    0x118(%rsp),%rdi
   12f2b:	00 
   12f2c:	48 85 ff             	test   %rdi,%rdi
   12f2f:	74 10                	je     12f41 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1531>
   12f31:	48 8b b4 24 a8 00 00 	mov    0xa8(%rsp),%rsi
   12f38:	00 
   12f39:	48 29 fe             	sub    %rdi,%rsi
   12f3c:	e8 1f 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f41:	48 8b bc 24 08 01 00 	mov    0x108(%rsp),%rdi
   12f48:	00 
   12f49:	48 85 ff             	test   %rdi,%rdi
   12f4c:	74 10                	je     12f5e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x154e>
   12f4e:	48 8b b4 24 b0 00 00 	mov    0xb0(%rsp),%rsi
   12f55:	00 
   12f56:	48 29 fe             	sub    %rdi,%rsi
   12f59:	e8 02 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f5e:	48 8b 84 24 78 06 00 	mov    0x678(%rsp),%rax
   12f65:	00 
   12f66:	64 48 2b 04 25 28 00 	sub    %fs:0x28,%rax
   12f6d:	00 00 
   12f6f:	0f 85 14 01 00 00    	jne    13089 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1679>
   12f75:	48 8d 65 d8          	lea    -0x28(%rbp),%rsp
   12f79:	31 c0                	xor    %eax,%eax
   12f7b:	5b                   	pop    %rbx
   12f7c:	41 5c                	pop    %r12
   12f7e:	41 5d                	pop    %r13
   12f80:	41 5e                	pop    %r14
   12f82:	41 5f                	pop    %r15
   12f84:	5d                   	pop    %rbp
   12f85:	c3                   	ret    
   12f86:	48 83 c3 18          	add    $0x18,%rbx
   12f8a:	48 3b 9c 24 20 01 00 	cmp    0x120(%rsp),%rbx
   12f91:	00 
   12f92:	0f 85 43 ff ff ff    	jne    12edb <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14cb>
   12f98:	48 83 bc 24 48 01 00 	cmpq   $0x0,0x148(%rsp)
   12f9f:	00 00 
   12fa1:	0f 85 65 ff ff ff    	jne    12f0c <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14fc>
   12fa7:	e9 78 ff ff ff       	jmp    12f24 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1514>
   12fac:	89 d9                	mov    %ebx,%ecx
   12fae:	31 c0                	xor    %eax,%eax
   12fb0:	c5 fa 10 04 c2       	vmovss (%rdx,%rax,8),%xmm0
   12fb5:	8b 74 c2 04          	mov    0x4(%rdx,%rax,8),%esi
   12fb9:	c4 c1 7a 11 04 86    	vmovss %xmm0,(%r14,%rax,4)
   12fbf:	41 89 34 87          	mov    %esi,(%r15,%rax,4)
   12fc3:	48 89 c6             	mov    %rax,%rsi
   12fc6:	48 83 c0 01          	add    $0x1,%rax
   12fca:	48 39 ce             	cmp    %rcx,%rsi
   12fcd:	75 e1                	jne    12fb0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x15a0>
   12fcf:	e9 c1 fe ff ff       	jmp    12e95 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12fd4:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   12fdb:	00 
   12fdc:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   12fe0:	48 c7 84 24 f0 01 00 	movq   $0x0,0x1f0(%rsp)
   12fe7:	00 00 00 00 00 
   12fec:	c5 f9 7f 84 24 e0 01 	vmovdqa %xmm0,0x1e0(%rsp)
   12ff3:	00 00 
   12ff5:	8b 00                	mov    (%rax),%eax
   12ff7:	85 c0                	test   %eax,%eax
   12ff9:	0f 8e 42 ff ff ff    	jle    12f41 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1531>
   12fff:	48 c7 84 24 20 01 00 	movq   $0x0,0x120(%rsp)
   13006:	00 00 00 00 00 
   1300b:	48 c7 84 24 18 01 00 	movq   $0x0,0x118(%rsp)
   13012:	00 00 00 00 00 
   13017:	48 c7 84 24 a8 00 00 	movq   $0x0,0xa8(%rsp)
   1301e:	00 00 00 00 00 
   13023:	48 c7 84 24 48 01 00 	movq   $0x0,0x148(%rsp)
   1302a:	00 00 00 00 00 
   1302f:	e9 6c ee ff ff       	jmp    11ea0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x490>
   13034:	4c 8b 9c 24 a0 00 00 	mov    0xa0(%rsp),%r11
   1303b:	00 
   1303c:	4c 8b 8c 24 98 00 00 	mov    0x98(%rsp),%r9
   13043:	00 
   13044:	89 f0                	mov    %esi,%eax
   13046:	e9 14 fd ff ff       	jmp    12d5f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x134f>
   1304b:	89 d9                	mov    %ebx,%ecx
   1304d:	31 c0                	xor    %eax,%eax
   1304f:	31 f6                	xor    %esi,%esi
   13051:	e9 8b fc ff ff       	jmp    12ce1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x12d1>
   13056:	4c 89 ac 24 b0 00 00 	mov    %r13,0xb0(%rsp)
   1305d:	00 
   1305e:	48 c7 84 24 08 01 00 	movq   $0x0,0x108(%rsp)
   13065:	00 00 00 00 00 
   1306a:	e9 5f ea ff ff       	jmp    11ace <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xbe>
   1306f:	48 8b 84 24 48 01 00 	mov    0x148(%rsp),%rax
   13076:	00 
   13077:	48 89 d9             	mov    %rbx,%rcx
   1307a:	31 d2                	xor    %edx,%edx
   1307c:	e9 42 ed ff ff       	jmp    11dc3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x3b3>
   13081:	c5 f8 77             	vzeroupper 
   13084:	e9 78 fe ff ff       	jmp    12f01 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14f1>
   13089:	e8 02 06 ff ff       	call   3690 <__stack_chk_fail@plt>
   1308e:	48 8d 3d cb 6f 01 00 	lea    0x16fcb(%rip),%rdi        # 2a060 <_fini+0x70>
   13095:	e8 c6 04 ff ff       	call   3560 <std::__throw_length_error(char const*)@plt>
   1309a:	48 8d 3d bf 6f 01 00 	lea    0x16fbf(%rip),%rdi        # 2a060 <_fini+0x70>
   130a1:	e8 ba 04 ff ff       	call   3560 <std::__throw_length_error(char const*)@plt>
   130a6:	f3 0f 1e fa          	endbr64 
   130aa:	49 89 c4             	mov    %rax,%r12
   130ad:	eb 12                	jmp    130c1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16b1>
   130af:	f3 0f 1e fa          	endbr64 
   130b3:	49 89 c4             	mov    %rax,%r12
   130b6:	eb 1c                	jmp    130d4 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16c4>
   130b8:	f3 0f 1e fa          	endbr64 
   130bc:	49 89 c4             	mov    %rax,%r12
   130bf:	eb 3e                	jmp    130ff <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16ef>
   130c1:	4c 89 ee             	mov    %r13,%rsi
   130c4:	c5 f8 77             	vzeroupper 
   130c7:	48 8b bc 24 18 01 00 	mov    0x118(%rsp),%rdi
   130ce:	00 
   130cf:	e8 8c 05 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   130d4:	48 8b b4 24 b0 00 00 	mov    0xb0(%rsp),%rsi
   130db:	00 
   130dc:	48 8b 84 24 08 01 00 	mov    0x108(%rsp),%rax
   130e3:	00 
   130e4:	48 29 c6             	sub    %rax,%rsi
   130e7:	48 85 c0             	test   %rax,%rax
   130ea:	74 3d                	je     13129 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1719>
   130ec:	48 89 c7             	mov    %rax,%rdi
   130ef:	c5 f8 77             	vzeroupper 
   130f2:	e8 69 05 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   130f7:	4c 89 e7             	mov    %r12,%rdi
   130fa:	e8 61 07 ff ff       	call   3860 <_Unwind_Resume@plt>
   130ff:	48 8d bc 24 e0 01 00 	lea    0x1e0(%rsp),%rdi
   13106:	00 
   13107:	c5 f8 77             	vzeroupper 
   1310a:	e8 81 03 ff ff       	call   3490 <std::vector<std::vector<Hit, std::allocator<Hit> >, std::allocator<std::vector<Hit, std::allocator<Hit> > > >::~vector()@plt>
   1310f:	48 8b b4 24 a8 00 00 	mov    0xa8(%rsp),%rsi
   13116:	00 
   13117:	48 8b 84 24 18 01 00 	mov    0x118(%rsp),%rax
   1311e:	00 
   1311f:	48 29 c6             	sub    %rax,%rsi
   13122:	48 85 c0             	test   %rax,%rax
   13125:	75 a0                	jne    130c7 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16b7>
   13127:	eb ab                	jmp    130d4 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16c4>
   13129:	c5 f8 77             	vzeroupper 
   1312c:	eb c9                	jmp    130f7 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16e7>
   1312e:	66 90                	xchg   %ax,%ax
