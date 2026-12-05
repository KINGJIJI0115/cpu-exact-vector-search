0000000000011a40 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)>:
   11a40:	f3 0f 1e fa          	endbr64 
   11a44:	55                   	push   %rbp
   11a45:	48 89 e5             	mov    %rsp,%rbp
   11a48:	41 57                	push   %r15
   11a4a:	41 56                	push   %r14
   11a4c:	41 55                	push   %r13
   11a4e:	41 54                	push   %r12
   11a50:	53                   	push   %rbx
   11a51:	48 63 da             	movslq %edx,%rbx
   11a54:	48 83 e4 c0          	and    $0xffffffffffffffc0,%rsp
   11a58:	48 81 ec 80 06 00 00 	sub    $0x680,%rsp
   11a5f:	48 8b 45 10          	mov    0x10(%rbp),%rax
   11a63:	48 89 bc 24 b8 00 00 	mov    %rdi,0xb8(%rsp)
   11a6a:	00 
   11a6b:	48 89 df             	mov    %rbx,%rdi
   11a6e:	89 94 24 14 01 00 00 	mov    %edx,0x114(%rsp)
   11a75:	89 8c 24 44 01 00 00 	mov    %ecx,0x144(%rsp)
   11a7c:	44 89 44 24 7c       	mov    %r8d,0x7c(%rsp)
   11a81:	4c 89 8c 24 a0 00 00 	mov    %r9,0xa0(%rsp)
   11a88:	00 
   11a89:	48 89 84 24 98 00 00 	mov    %rax,0x98(%rsp)
   11a90:	00 
   11a91:	64 48 8b 04 25 28 00 	mov    %fs:0x28,%rax
   11a98:	00 00 
   11a9a:	48 89 84 24 78 06 00 	mov    %rax,0x678(%rsp)
   11aa1:	00 
   11aa2:	31 c0                	xor    %eax,%eax
   11aa4:	48 89 d8             	mov    %rbx,%rax
   11aa7:	48 c1 e0 06          	shl    $0x6,%rax
   11aab:	48 c1 ef 3d          	shr    $0x3d,%rdi
   11aaf:	0f 85 15 16 00 00    	jne    130ca <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x168a>
   11ab5:	49 89 dd             	mov    %rbx,%r13
   11ab8:	49 89 f4             	mov    %rsi,%r12
   11abb:	49 c1 e5 08          	shl    $0x8,%r13
   11abf:	48 85 c0             	test   %rax,%rax
   11ac2:	0f 84 be 15 00 00    	je     13086 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1646>
   11ac8:	4c 89 ef             	mov    %r13,%rdi
   11acb:	e8 70 1b ff ff       	call   3640 <operator new(unsigned long)@plt>
   11ad0:	4a 8d 34 28          	lea    (%rax,%r13,1),%rsi
   11ad4:	48 8d 78 04          	lea    0x4(%rax),%rdi
   11ad8:	48 89 84 24 08 01 00 	mov    %rax,0x108(%rsp)
   11adf:	00 
   11ae0:	48 89 b4 24 b0 00 00 	mov    %rsi,0xb0(%rsp)
   11ae7:	00 
   11ae8:	c7 00 00 00 00 00    	movl   $0x0,(%rax)
   11aee:	48 39 f7             	cmp    %rsi,%rdi
   11af1:	74 0b                	je     11afe <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xbe>
   11af3:	49 8d 55 fc          	lea    -0x4(%r13),%rdx
   11af7:	31 f6                	xor    %esi,%esi
   11af9:	e8 72 1a ff ff       	call   3570 <memset@plt>
   11afe:	48 89 d8             	mov    %rbx,%rax
   11b01:	48 c1 e8 3d          	shr    $0x3d,%rax
   11b05:	0f 85 b3 15 00 00    	jne    130be <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x167e>
   11b0b:	4c 8d 2c 9d 00 00 00 	lea    0x0(,%rbx,4),%r13
   11b12:	00 
   11b13:	48 85 db             	test   %rbx,%rbx
   11b16:	0f 84 e8 14 00 00    	je     13004 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x15c4>
   11b1c:	4c 89 ef             	mov    %r13,%rdi
   11b1f:	e8 1c 1b ff ff       	call   3640 <operator new(unsigned long)@plt>
   11b24:	4a 8d 3c 28          	lea    (%rax,%r13,1),%rdi
   11b28:	48 89 84 24 18 01 00 	mov    %rax,0x118(%rsp)
   11b2f:	00 
   11b30:	48 89 bc 24 a8 00 00 	mov    %rdi,0xa8(%rsp)
   11b37:	00 
   11b38:	48 39 c7             	cmp    %rax,%rdi
   11b3b:	74 0d                	je     11b4a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x10a>
   11b3d:	48 89 c7             	mov    %rax,%rdi
   11b40:	4c 89 ea             	mov    %r13,%rdx
   11b43:	31 f6                	xor    %esi,%esi
   11b45:	e8 26 1a ff ff       	call   3570 <memset@plt>
   11b4a:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11b51:	85 ff                	test   %edi,%edi
   11b53:	0f 8e dc 01 00 00    	jle    11d35 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x2f5>
   11b59:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11b60:	48 8b 94 24 18 01 00 	mov    0x118(%rsp),%rdx
   11b67:	00 
   11b68:	48 8b 84 24 08 01 00 	mov    0x108(%rsp),%rax
   11b6f:	00 
   11b70:	62 f1 7d 48 6f 2d 86 	vmovdqa32 0x19686(%rip),%zmm5        # 2b200 <_fini+0x11e0>
   11b77:	96 01 00 
   11b7a:	62 f1 7d 48 6f 25 bc 	vmovdqa32 0x196bc(%rip),%zmm4        # 2b240 <_fini+0x1220>
   11b81:	96 01 00 
   11b84:	8d 4f ff             	lea    -0x1(%rdi),%ecx
   11b87:	48 c1 e1 09          	shl    $0x9,%rcx
   11b8b:	49 8d 8c 0c 00 02 00 	lea    0x200(%r12,%rcx,1),%rcx
   11b92:	00 
   11b93:	62 d1 7c 48 10 04 24 	vmovups (%r12),%zmm0
   11b9a:	62 d1 7c 48 10 14 24 	vmovups (%r12),%zmm2
   11ba1:	49 81 c4 00 02 00 00 	add    $0x200,%r12
   11ba8:	48 05 00 01 00 00    	add    $0x100,%rax
   11bae:	62 d1 7c 48 10 5c 24 	vmovups -0x180(%r12),%zmm3
   11bb5:	fa 
   11bb6:	62 d2 5d 48 7f 44 24 	vpermt2ps -0x1c0(%r12),%zmm4,%zmm0
   11bbd:	f9 
   11bbe:	62 d2 55 48 7f 54 24 	vpermt2ps -0x1c0(%r12),%zmm5,%zmm2
   11bc5:	f9 
   11bc6:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11bcc:	62 f1 75 48 72 f0 10 	vpslld $0x10,%zmm0,%zmm1
   11bd3:	62 f1 7e 48 5b d2    	vcvttps2dq %zmm2,%zmm2
   11bd9:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11bdf:	62 d2 55 48 7f 5c 24 	vpermt2ps -0x140(%r12),%zmm5,%zmm3
   11be6:	fb 
   11be7:	62 f1 75 48 eb ca    	vpord  %zmm2,%zmm1,%zmm1
   11bed:	62 f1 7e 48 7f 48 fc 	vmovdqu32 %zmm1,-0x100(%rax)
   11bf4:	62 f2 6d 48 40 d2    	vpmulld %zmm2,%zmm2,%zmm2
   11bfa:	62 d1 7c 48 10 4c 24 	vmovups -0x180(%r12),%zmm1
   11c01:	fa 
   11c02:	62 f1 7e 48 5b db    	vcvttps2dq %zmm3,%zmm3
   11c08:	62 d2 5d 48 7f 4c 24 	vpermt2ps -0x140(%r12),%zmm4,%zmm1
   11c0f:	fb 
   11c10:	62 f1 7e 48 5b c9    	vcvttps2dq %zmm1,%zmm1
   11c16:	62 f1 4d 48 72 f1 10 	vpslld $0x10,%zmm1,%zmm6
   11c1d:	62 f2 75 48 40 c9    	vpmulld %zmm1,%zmm1,%zmm1
   11c23:	62 f1 4d 48 eb f3    	vpord  %zmm3,%zmm6,%zmm6
   11c29:	62 f2 65 48 40 db    	vpmulld %zmm3,%zmm3,%zmm3
   11c2f:	62 f1 7e 48 7f 70 fd 	vmovdqu32 %zmm6,-0xc0(%rax)
   11c36:	62 f1 7d 48 fe d2    	vpaddd %zmm2,%zmm0,%zmm2
   11c3c:	62 d1 7c 48 10 44 24 	vmovups -0x100(%r12),%zmm0
   11c43:	fc 
   11c44:	62 d2 5d 48 7f 44 24 	vpermt2ps -0xc0(%r12),%zmm4,%zmm0
   11c4b:	fd 
   11c4c:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11c52:	62 f1 65 48 fe d9    	vpaddd %zmm1,%zmm3,%zmm3
   11c58:	62 d1 7c 48 10 4c 24 	vmovups -0x100(%r12),%zmm1
   11c5f:	fc 
   11c60:	62 f1 6d 48 fe d3    	vpaddd %zmm3,%zmm2,%zmm2
   11c66:	62 f1 65 48 72 f0 10 	vpslld $0x10,%zmm0,%zmm3
   11c6d:	62 d2 55 48 7f 4c 24 	vpermt2ps -0xc0(%r12),%zmm5,%zmm1
   11c74:	fd 
   11c75:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11c7b:	62 f1 7e 48 5b c9    	vcvttps2dq %zmm1,%zmm1
   11c81:	62 f1 65 48 eb d9    	vpord  %zmm1,%zmm3,%zmm3
   11c87:	62 f2 75 48 40 c9    	vpmulld %zmm1,%zmm1,%zmm1
   11c8d:	62 f1 7e 48 7f 58 fe 	vmovdqu32 %zmm3,-0x80(%rax)
   11c94:	62 f1 7d 48 fe c9    	vpaddd %zmm1,%zmm0,%zmm1
   11c9a:	62 d1 7c 48 10 44 24 	vmovups -0x80(%r12),%zmm0
   11ca1:	fe 
   11ca2:	62 f1 75 48 fe ca    	vpaddd %zmm2,%zmm1,%zmm1
   11ca8:	62 d1 7c 48 10 54 24 	vmovups -0x80(%r12),%zmm2
   11caf:	fe 
   11cb0:	62 d2 55 48 7f 44 24 	vpermt2ps -0x40(%r12),%zmm5,%zmm0
   11cb7:	ff 
   11cb8:	62 d2 5d 48 7f 54 24 	vpermt2ps -0x40(%r12),%zmm4,%zmm2
   11cbf:	ff 
   11cc0:	62 f1 7e 48 5b c0    	vcvttps2dq %zmm0,%zmm0
   11cc6:	62 f1 7e 48 5b d2    	vcvttps2dq %zmm2,%zmm2
   11ccc:	62 f1 65 48 72 f2 10 	vpslld $0x10,%zmm2,%zmm3
   11cd3:	62 f2 6d 48 40 d2    	vpmulld %zmm2,%zmm2,%zmm2
   11cd9:	62 f1 65 48 eb d8    	vpord  %zmm0,%zmm3,%zmm3
   11cdf:	62 f2 7d 48 40 c0    	vpmulld %zmm0,%zmm0,%zmm0
   11ce5:	62 f1 7e 48 7f 58 ff 	vmovdqu32 %zmm3,-0x40(%rax)
   11cec:	62 f1 7d 48 fe c2    	vpaddd %zmm2,%zmm0,%zmm0
   11cf2:	62 f1 7d 48 fe c1    	vpaddd %zmm1,%zmm0,%zmm0
   11cf8:	62 f3 fd 48 3b c1 01 	vextracti64x4 $0x1,%zmm0,%ymm1
   11cff:	c5 f5 fe c8          	vpaddd %ymm0,%ymm1,%ymm1
   11d03:	c4 e3 7d 39 c8 01    	vextracti128 $0x1,%ymm1,%xmm0
   11d09:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11d0d:	c5 f1 73 d8 08       	vpsrldq $0x8,%xmm0,%xmm1
   11d12:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11d16:	c5 f1 73 d8 04       	vpsrldq $0x4,%xmm0,%xmm1
   11d1b:	c5 f9 fe c1          	vpaddd %xmm1,%xmm0,%xmm0
   11d1f:	c5 f9 7e c6          	vmovd  %xmm0,%esi
   11d23:	01 32                	add    %esi,(%rdx)
   11d25:	48 83 c2 04          	add    $0x4,%rdx
   11d29:	49 39 cc             	cmp    %rcx,%r12
   11d2c:	0f 85 61 fe ff ff    	jne    11b93 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x153>
   11d32:	c5 f8 77             	vzeroupper 
   11d35:	4c 8d 24 5b          	lea    (%rbx,%rbx,2),%r12
   11d39:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11d3d:	c5 fa 7f 84 24 e8 01 	vmovdqu %xmm0,0x1e8(%rsp)
   11d44:	00 00 
   11d46:	49 c1 e4 03          	shl    $0x3,%r12
   11d4a:	4c 89 e7             	mov    %r12,%rdi
   11d4d:	e8 ee 18 ff ff       	call   3640 <operator new(unsigned long)@plt>
   11d52:	c4 e1 f9 6e f8       	vmovq  %rax,%xmm7
   11d57:	49 01 c4             	add    %rax,%r12
   11d5a:	48 89 84 24 48 01 00 	mov    %rax,0x148(%rsp)
   11d61:	00 
   11d62:	48 8d 43 ff          	lea    -0x1(%rbx),%rax
   11d66:	c5 c1 6c c7          	vpunpcklqdq %xmm7,%xmm7,%xmm0
   11d6a:	4c 89 a4 24 20 01 00 	mov    %r12,0x120(%rsp)
   11d71:	00 
   11d72:	4c 89 a4 24 f0 01 00 	mov    %r12,0x1f0(%rsp)
   11d79:	00 
   11d7a:	c5 f9 7f 84 24 e0 01 	vmovdqa %xmm0,0x1e0(%rsp)
   11d81:	00 00 
   11d83:	48 83 f8 06          	cmp    $0x6,%rax
   11d87:	0f 86 12 13 00 00    	jbe    1309f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x165f>
   11d8d:	48 89 da             	mov    %rbx,%rdx
   11d90:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11d97:	00 
   11d98:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11d9c:	48 c1 ea 03          	shr    $0x3,%rdx
   11da0:	48 8d 14 52          	lea    (%rdx,%rdx,2),%rdx
   11da4:	48 89 f8             	mov    %rdi,%rax
   11da7:	48 c1 e2 06          	shl    $0x6,%rdx
   11dab:	48 01 fa             	add    %rdi,%rdx
   11dae:	62 f1 fe 48 7f 00    	vmovdqu64 %zmm0,(%rax)
   11db4:	48 05 c0 00 00 00    	add    $0xc0,%rax
   11dba:	62 f1 fe 48 7f 40 fe 	vmovdqu64 %zmm0,-0x80(%rax)
   11dc1:	62 f1 fe 48 7f 40 ff 	vmovdqu64 %zmm0,-0x40(%rax)
   11dc8:	48 39 c2             	cmp    %rax,%rdx
   11dcb:	75 e1                	jne    11dae <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x36e>
   11dcd:	48 89 da             	mov    %rbx,%rdx
   11dd0:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11dd7:	00 
   11dd8:	48 89 d9             	mov    %rbx,%rcx
   11ddb:	48 83 e2 f8          	and    $0xfffffffffffffff8,%rdx
   11ddf:	48 8d 04 52          	lea    (%rdx,%rdx,2),%rax
   11de3:	48 29 d1             	sub    %rdx,%rcx
   11de6:	48 8d 04 c7          	lea    (%rdi,%rax,8),%rax
   11dea:	48 39 d3             	cmp    %rdx,%rbx
   11ded:	0f 84 8f 00 00 00    	je     11e82 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11df3:	48 29 d3             	sub    %rdx,%rbx
   11df6:	48 8d 73 ff          	lea    -0x1(%rbx),%rsi
   11dfa:	48 83 fe 03          	cmp    $0x3,%rsi
   11dfe:	76 39                	jbe    11e39 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x3f9>
   11e00:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   11e07:	00 
   11e08:	48 8d 14 52          	lea    (%rdx,%rdx,2),%rdx
   11e0c:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11e10:	48 8d 14 d7          	lea    (%rdi,%rdx,8),%rdx
   11e14:	c5 fe 7f 02          	vmovdqu %ymm0,(%rdx)
   11e18:	c5 fe 7f 42 20       	vmovdqu %ymm0,0x20(%rdx)
   11e1d:	c5 fe 7f 42 40       	vmovdqu %ymm0,0x40(%rdx)
   11e22:	48 89 da             	mov    %rbx,%rdx
   11e25:	48 83 e2 fc          	and    $0xfffffffffffffffc,%rdx
   11e29:	48 8d 34 52          	lea    (%rdx,%rdx,2),%rsi
   11e2d:	48 29 d1             	sub    %rdx,%rcx
   11e30:	48 8d 04 f0          	lea    (%rax,%rsi,8),%rax
   11e34:	48 39 da             	cmp    %rbx,%rdx
   11e37:	74 49                	je     11e82 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e39:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   11e3d:	48 c7 40 10 00 00 00 	movq   $0x0,0x10(%rax)
   11e44:	00 
   11e45:	c5 fa 7f 00          	vmovdqu %xmm0,(%rax)
   11e49:	48 83 f9 01          	cmp    $0x1,%rcx
   11e4d:	74 33                	je     11e82 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e4f:	48 c7 40 28 00 00 00 	movq   $0x0,0x28(%rax)
   11e56:	00 
   11e57:	c5 fa 7f 40 18       	vmovdqu %xmm0,0x18(%rax)
   11e5c:	48 83 f9 02          	cmp    $0x2,%rcx
   11e60:	74 20                	je     11e82 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e62:	48 c7 40 40 00 00 00 	movq   $0x0,0x40(%rax)
   11e69:	00 
   11e6a:	c5 fa 7f 40 30       	vmovdqu %xmm0,0x30(%rax)
   11e6f:	48 83 f9 03          	cmp    $0x3,%rcx
   11e73:	74 0d                	je     11e82 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x442>
   11e75:	48 c7 40 58 00 00 00 	movq   $0x0,0x58(%rax)
   11e7c:	00 
   11e7d:	c5 fa 7f 40 48       	vmovdqu %xmm0,0x48(%rax)
   11e82:	48 8b 84 24 20 01 00 	mov    0x120(%rsp),%rax
   11e89:	00 
   11e8a:	4c 63 a4 24 44 01 00 	movslq 0x144(%rsp),%r12
   11e91:	00 
   11e92:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   11e99:	00 
   11e9a:	48 89 84 24 e8 01 00 	mov    %rax,0x1e8(%rsp)
   11ea1:	00 
   11ea2:	c5 f8 77             	vzeroupper 
   11ea5:	4c 89 e6             	mov    %r12,%rsi
   11ea8:	48 89 df             	mov    %rbx,%rdi
   11eab:	e8 d0 17 ff ff       	call   3680 <std::vector<Hit, std::allocator<Hit> >::reserve(unsigned long)@plt>
   11eb0:	48 83 c3 18          	add    $0x18,%rbx
   11eb4:	48 39 9c 24 20 01 00 	cmp    %rbx,0x120(%rsp)
   11ebb:	00 
   11ebc:	75 e7                	jne    11ea5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x465>
   11ebe:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   11ec5:	00 
   11ec6:	8b 00                	mov    (%rax),%eax
   11ec8:	85 c0                	test   %eax,%eax
   11eca:	0f 8e 23 0c 00 00    	jle    12af3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x10b3>
   11ed0:	c7 84 24 04 01 00 00 	movl   $0x0,0x104(%rsp)
   11ed7:	00 00 00 00 
   11edb:	48 63 54 24 7c       	movslq 0x7c(%rsp),%rdx
   11ee0:	48 c7 84 24 80 00 00 	movq   $0x0,0x80(%rsp)
   11ee7:	00 00 00 00 00 
   11eec:	48 8d 1c 95 00 00 00 	lea    0x0(,%rdx,4),%rbx
   11ef3:	00 
   11ef4:	48 89 5c 24 68       	mov    %rbx,0x68(%rsp)
   11ef9:	48 8d 9c 24 d8 01 00 	lea    0x1d8(%rsp),%rbx
   11f00:	00 
   11f01:	48 89 9c 24 58 01 00 	mov    %rbx,0x158(%rsp)
   11f08:	00 
   11f09:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   11f10:	8b 5c 24 7c          	mov    0x7c(%rsp),%ebx
   11f14:	8b 8c 24 14 01 00 00 	mov    0x114(%rsp),%ecx
   11f1b:	89 bc 24 30 01 00 00 	mov    %edi,0x130(%rsp)
   11f22:	89 7c 24 78          	mov    %edi,0x78(%rsp)
   11f26:	01 df                	add    %ebx,%edi
   11f28:	89 bc 24 04 01 00 00 	mov    %edi,0x104(%rsp)
   11f2f:	85 c9                	test   %ecx,%ecx
   11f31:	0f 8e a2 0b 00 00    	jle    12ad9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   11f37:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   11f3e:	00 
   11f3f:	8b bc 24 14 01 00 00 	mov    0x114(%rsp),%edi
   11f46:	c7 84 24 50 01 00 00 	movl   $0x0,0x150(%rsp)
   11f4d:	00 00 00 00 
   11f51:	8d 77 ff             	lea    -0x1(%rdi),%esi
   11f54:	48 89 9c 24 90 00 00 	mov    %rbx,0x90(%rsp)
   11f5b:	00 
   11f5c:	48 8b 9c 24 18 01 00 	mov    0x118(%rsp),%rbx
   11f63:	00 
   11f64:	89 b4 24 00 01 00 00 	mov    %esi,0x100(%rsp)
   11f6b:	83 e6 f0             	and    $0xfffffff0,%esi
   11f6e:	48 89 9c 24 28 01 00 	mov    %rbx,0x128(%rsp)
   11f75:	00 
   11f76:	8d 5e 10             	lea    0x10(%rsi),%ebx
   11f79:	89 5c 24 74          	mov    %ebx,0x74(%rsp)
   11f7d:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   11f84:	39 f8                	cmp    %edi,%eax
   11f86:	0f 4e f8             	cmovle %eax,%edi
   11f89:	39 bc 24 30 01 00 00 	cmp    %edi,0x130(%rsp)
   11f90:	0f 8d 43 0b 00 00    	jge    12ad9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   11f96:	4c 63 bc 24 00 01 00 	movslq 0x100(%rsp),%r15
   11f9d:	00 
   11f9e:	4c 63 b4 24 50 01 00 	movslq 0x150(%rsp),%r14
   11fa5:	00 
   11fa6:	4d 63 df             	movslq %r15d,%r11
   11fa9:	41 8d 56 01          	lea    0x1(%r14),%edx
   11fad:	45 8d 56 07          	lea    0x7(%r14),%r10d
   11fb1:	45 39 fe             	cmp    %r15d,%r14d
   11fb4:	4d 0f 4e de          	cmovle %r14,%r11
   11fb8:	49 c1 e3 08          	shl    $0x8,%r11
   11fbc:	44 39 fa             	cmp    %r15d,%edx
   11fbf:	41 0f 4f d7          	cmovg  %r15d,%edx
   11fc3:	4c 63 ca             	movslq %edx,%r9
   11fc6:	41 8d 56 02          	lea    0x2(%r14),%edx
   11fca:	49 c1 e1 08          	shl    $0x8,%r9
   11fce:	44 39 fa             	cmp    %r15d,%edx
   11fd1:	41 0f 4f d7          	cmovg  %r15d,%edx
   11fd5:	4c 63 c2             	movslq %edx,%r8
   11fd8:	41 8d 56 03          	lea    0x3(%r14),%edx
   11fdc:	49 c1 e0 08          	shl    $0x8,%r8
   11fe0:	48 63 fa             	movslq %edx,%rdi
   11fe3:	44 39 fa             	cmp    %r15d,%edx
   11fe6:	49 0f 4f ff          	cmovg  %r15,%rdi
   11fea:	41 8d 56 04          	lea    0x4(%r14),%edx
   11fee:	48 63 f2             	movslq %edx,%rsi
   11ff1:	48 c1 e7 08          	shl    $0x8,%rdi
   11ff5:	44 39 fa             	cmp    %r15d,%edx
   11ff8:	41 8d 56 05          	lea    0x5(%r14),%edx
   11ffc:	49 0f 4f f7          	cmovg  %r15,%rsi
   12000:	48 63 ca             	movslq %edx,%rcx
   12003:	48 c1 e6 08          	shl    $0x8,%rsi
   12007:	44 39 fa             	cmp    %r15d,%edx
   1200a:	41 8d 56 06          	lea    0x6(%r14),%edx
   1200e:	49 0f 4f cf          	cmovg  %r15,%rcx
   12012:	48 c1 e1 08          	shl    $0x8,%rcx
   12016:	44 39 fa             	cmp    %r15d,%edx
   12019:	41 0f 4f d7          	cmovg  %r15d,%edx
   1201d:	48 63 d2             	movslq %edx,%rdx
   12020:	48 c1 e2 08          	shl    $0x8,%rdx
   12024:	45 39 fa             	cmp    %r15d,%r10d
   12027:	45 0f 4f d7          	cmovg  %r15d,%r10d
   1202b:	4d 63 d2             	movslq %r10d,%r10
   1202e:	4c 89 d3             	mov    %r10,%rbx
   12031:	45 8d 56 08          	lea    0x8(%r14),%r10d
   12035:	48 c1 e3 08          	shl    $0x8,%rbx
   12039:	45 39 fa             	cmp    %r15d,%r10d
   1203c:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12040:	4d 63 d2             	movslq %r10d,%r10
   12043:	49 c1 e2 08          	shl    $0x8,%r10
   12047:	4d 89 d4             	mov    %r10,%r12
   1204a:	45 8d 56 09          	lea    0x9(%r14),%r10d
   1204e:	45 39 fa             	cmp    %r15d,%r10d
   12051:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12055:	4d 63 d2             	movslq %r10d,%r10
   12058:	49 c1 e2 08          	shl    $0x8,%r10
   1205c:	4d 89 d5             	mov    %r10,%r13
   1205f:	45 8d 56 0a          	lea    0xa(%r14),%r10d
   12063:	45 39 fa             	cmp    %r15d,%r10d
   12066:	45 0f 4f d7          	cmovg  %r15d,%r10d
   1206a:	4d 63 d2             	movslq %r10d,%r10
   1206d:	4d 89 d6             	mov    %r10,%r14
   12070:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   12077:	00 
   12078:	49 c1 e6 08          	shl    $0x8,%r14
   1207c:	41 83 c2 0b          	add    $0xb,%r10d
   12080:	45 39 fa             	cmp    %r15d,%r10d
   12083:	45 0f 4f d7          	cmovg  %r15d,%r10d
   12087:	4d 63 d2             	movslq %r10d,%r10
   1208a:	4d 89 d7             	mov    %r10,%r15
   1208d:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   12094:	00 
   12095:	49 c1 e7 08          	shl    $0x8,%r15
   12099:	4c 89 bc 24 b8 01 00 	mov    %r15,0x1b8(%rsp)
   120a0:	00 
   120a1:	44 8b bc 24 00 01 00 	mov    0x100(%rsp),%r15d
   120a8:	00 
   120a9:	41 83 c2 0c          	add    $0xc,%r10d
   120ad:	45 39 fa             	cmp    %r15d,%r10d
   120b0:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120b4:	4d 63 d2             	movslq %r10d,%r10
   120b7:	49 c1 e2 08          	shl    $0x8,%r10
   120bb:	4c 89 94 24 88 01 00 	mov    %r10,0x188(%rsp)
   120c2:	00 
   120c3:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   120ca:	00 
   120cb:	41 83 c2 0d          	add    $0xd,%r10d
   120cf:	45 39 fa             	cmp    %r15d,%r10d
   120d2:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120d6:	4d 63 d2             	movslq %r10d,%r10
   120d9:	49 c1 e2 08          	shl    $0x8,%r10
   120dd:	4c 89 94 24 80 01 00 	mov    %r10,0x180(%rsp)
   120e4:	00 
   120e5:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   120ec:	00 
   120ed:	41 83 c2 0e          	add    $0xe,%r10d
   120f1:	45 39 fa             	cmp    %r15d,%r10d
   120f4:	45 0f 4f d7          	cmovg  %r15d,%r10d
   120f8:	4d 63 d2             	movslq %r10d,%r10
   120fb:	49 c1 e2 08          	shl    $0x8,%r10
   120ff:	4c 89 94 24 78 01 00 	mov    %r10,0x178(%rsp)
   12106:	00 
   12107:	44 8b 94 24 50 01 00 	mov    0x150(%rsp),%r10d
   1210e:	00 
   1210f:	41 83 c2 0f          	add    $0xf,%r10d
   12113:	45 39 fa             	cmp    %r15d,%r10d
   12116:	45 0f 4f d7          	cmovg  %r15d,%r10d
   1211a:	4d 63 d2             	movslq %r10d,%r10
   1211d:	49 c1 e2 08          	shl    $0x8,%r10
   12121:	4c 89 94 24 70 01 00 	mov    %r10,0x170(%rsp)
   12128:	00 
   12129:	44 8b 94 24 14 01 00 	mov    0x114(%rsp),%r10d
   12130:	00 
   12131:	44 2b 94 24 50 01 00 	sub    0x150(%rsp),%r10d
   12138:	00 
   12139:	45 89 d7             	mov    %r10d,%r15d
   1213c:	41 ba 10 00 00 00    	mov    $0x10,%r10d
   12142:	45 39 d7             	cmp    %r10d,%r15d
   12145:	44 89 bc 24 40 01 00 	mov    %r15d,0x140(%rsp)
   1214c:	00 
   1214d:	45 89 d7             	mov    %r10d,%r15d
   12150:	44 0f 4e bc 24 40 01 	cmovle 0x140(%rsp),%r15d
   12157:	00 00 
   12159:	4c 8b 94 24 08 01 00 	mov    0x108(%rsp),%r10
   12160:	00 
   12161:	44 89 bc 24 40 01 00 	mov    %r15d,0x140(%rsp)
   12168:	00 
   12169:	44 8b 7c 24 78       	mov    0x78(%rsp),%r15d
   1216e:	4c 01 d6             	add    %r10,%rsi
   12171:	4d 01 d3             	add    %r10,%r11
   12174:	4d 01 d1             	add    %r10,%r9
   12177:	4c 01 d7             	add    %r10,%rdi
   1217a:	41 83 c7 08          	add    $0x8,%r15d
   1217e:	48 89 74 24 60       	mov    %rsi,0x60(%rsp)
   12183:	49 8d 34 0a          	lea    (%r10,%rcx,1),%rsi
   12187:	4c 01 d3             	add    %r10,%rbx
   1218a:	44 89 bc 24 b0 01 00 	mov    %r15d,0x1b0(%rsp)
   12191:	00 
   12192:	4c 8b bc 24 80 00 00 	mov    0x80(%rsp),%r15
   12199:	00 
   1219a:	4c 89 9c 24 a8 01 00 	mov    %r11,0x1a8(%rsp)
   121a1:	00 
   121a2:	4f 8d 1c 02          	lea    (%r10,%r8,1),%r11
   121a6:	4c 89 bc 24 88 00 00 	mov    %r15,0x88(%rsp)
   121ad:	00 
   121ae:	44 8b bc 24 30 01 00 	mov    0x130(%rsp),%r15d
   121b5:	00 
   121b6:	48 89 74 24 58       	mov    %rsi,0x58(%rsp)
   121bb:	49 8d 34 12          	lea    (%r10,%rdx,1),%rsi
   121bf:	4c 89 8c 24 a0 01 00 	mov    %r9,0x1a0(%rsp)
   121c6:	00 
   121c7:	4d 89 d1             	mov    %r10,%r9
   121ca:	48 89 bc 24 90 01 00 	mov    %rdi,0x190(%rsp)
   121d1:	00 
   121d2:	4c 89 d7             	mov    %r10,%rdi
   121d5:	48 89 74 24 50       	mov    %rsi,0x50(%rsp)
   121da:	44 89 bc 24 54 01 00 	mov    %r15d,0x154(%rsp)
   121e1:	00 
   121e2:	4c 89 9c 24 98 01 00 	mov    %r11,0x198(%rsp)
   121e9:	00 
   121ea:	48 89 5c 24 48       	mov    %rbx,0x48(%rsp)
   121ef:	4b 8d 1c 22          	lea    (%r10,%r12,1),%rbx
   121f3:	48 8b b4 24 b8 01 00 	mov    0x1b8(%rsp),%rsi
   121fa:	00 
   121fb:	48 89 5c 24 40       	mov    %rbx,0x40(%rsp)
   12200:	4b 8d 1c 2a          	lea    (%r10,%r13,1),%rbx
   12204:	48 89 5c 24 38       	mov    %rbx,0x38(%rsp)
   12209:	4b 8d 1c 32          	lea    (%r10,%r14,1),%rbx
   1220d:	48 89 5c 24 30       	mov    %rbx,0x30(%rsp)
   12212:	49 8d 1c 32          	lea    (%r10,%rsi,1),%rbx
   12216:	4c 8b 94 24 88 01 00 	mov    0x188(%rsp),%r10
   1221d:	00 
   1221e:	48 89 5c 24 28       	mov    %rbx,0x28(%rsp)
   12223:	4b 8d 34 11          	lea    (%r9,%r10,1),%rsi
   12227:	4c 8b 94 24 80 01 00 	mov    0x180(%rsp),%r10
   1222e:	00 
   1222f:	48 89 74 24 20       	mov    %rsi,0x20(%rsp)
   12234:	4b 8d 1c 11          	lea    (%r9,%r10,1),%rbx
   12238:	4c 8b 94 24 78 01 00 	mov    0x178(%rsp),%r10
   1223f:	00 
   12240:	48 89 5c 24 18       	mov    %rbx,0x18(%rsp)
   12245:	4b 8d 34 11          	lea    (%r9,%r10,1),%rsi
   12249:	4c 8b 94 24 70 01 00 	mov    0x170(%rsp),%r10
   12250:	00 
   12251:	48 89 74 24 10       	mov    %rsi,0x10(%rsp)
   12256:	4c 01 d7             	add    %r10,%rdi
   12259:	48 89 7c 24 08       	mov    %rdi,0x8(%rsp)
   1225e:	c5 d9 ef e4          	vpxor  %xmm4,%xmm4,%xmm4
   12262:	48 8b 74 24 60       	mov    0x60(%rsp),%rsi
   12267:	48 8b 7c 24 58       	mov    0x58(%rsp),%rdi
   1226c:	89 84 24 b8 01 00 00 	mov    %eax,0x1b8(%rsp)
   12273:	4c 8b 44 24 50       	mov    0x50(%rsp),%r8
   12278:	4c 8b 4c 24 48       	mov    0x48(%rsp),%r9
   1227d:	62 f1 fd 48 6f ec    	vmovdqa64 %zmm4,%zmm5
   12283:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x280(%rsp)
   1228a:	0a 
   1228b:	4c 8b 54 24 40       	mov    0x40(%rsp),%r10
   12290:	4c 8b 5c 24 38       	mov    0x38(%rsp),%r11
   12295:	62 f1 fd 48 6f f4    	vmovdqa64 %zmm4,%zmm6
   1229b:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x2c0(%rsp)
   122a2:	0b 
   122a3:	4c 8b 64 24 28       	mov    0x28(%rsp),%r12
   122a8:	4c 8b 6c 24 20       	mov    0x20(%rsp),%r13
   122ad:	62 f1 fd 48 6f fc    	vmovdqa64 %zmm4,%zmm7
   122b3:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x300(%rsp)
   122ba:	0c 
   122bb:	4c 8b 74 24 18       	mov    0x18(%rsp),%r14
   122c0:	8b 9c 24 54 01 00 00 	mov    0x154(%rsp),%ebx
   122c7:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x340(%rsp)
   122ce:	0d 
   122cf:	62 e1 fd 48 6f cc    	vmovdqa64 %zmm4,%zmm17
   122d5:	4c 8b 7c 24 10       	mov    0x10(%rsp),%r15
   122da:	62 e1 fd 08 6e 54 24 	vmovq  0x8(%rsp),%xmm18
   122e1:	01 
   122e2:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x380(%rsp)
   122e9:	0e 
   122ea:	62 e1 fd 48 6f c4    	vmovdqa64 %zmm4,%zmm16
   122f0:	85 db                	test   %ebx,%ebx
   122f2:	8d 4b 07             	lea    0x7(%rbx),%ecx
   122f5:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x3c0(%rsp)
   122fc:	0f 
   122fd:	62 71 fd 48 6f fc    	vmovdqa64 %zmm4,%zmm15
   12303:	0f 49 cb             	cmovns %ebx,%ecx
   12306:	31 d2                	xor    %edx,%edx
   12308:	48 8b 9c 24 b8 00 00 	mov    0xb8(%rsp),%rbx
   1230f:	00 
   12310:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x400(%rsp)
   12317:	10 
   12318:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x440(%rsp)
   1231f:	11 
   12320:	62 71 fd 48 6f f4    	vmovdqa64 %zmm4,%zmm14
   12326:	62 71 fd 48 6f ec    	vmovdqa64 %zmm4,%zmm13
   1232c:	c1 f9 03             	sar    $0x3,%ecx
   1232f:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x480(%rsp)
   12336:	12 
   12337:	62 71 fd 48 6f e4    	vmovdqa64 %zmm4,%zmm12
   1233d:	62 71 fd 48 6f dc    	vmovdqa64 %zmm4,%zmm11
   12343:	48 63 c9             	movslq %ecx,%rcx
   12346:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x4c0(%rsp)
   1234d:	13 
   1234e:	62 71 fd 48 6f d4    	vmovdqa64 %zmm4,%zmm10
   12354:	62 71 fd 48 6f cc    	vmovdqa64 %zmm4,%zmm9
   1235a:	48 c1 e1 0a          	shl    $0xa,%rcx
   1235e:	48 03 4b 20          	add    0x20(%rbx),%rcx
   12362:	48 8b 5c 24 30       	mov    0x30(%rsp),%rbx
   12367:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x500(%rsp)
   1236e:	14 
   1236f:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x540(%rsp)
   12376:	15 
   12377:	48 89 c8             	mov    %rcx,%rax
   1237a:	62 71 fd 48 6f c4    	vmovdqa64 %zmm4,%zmm8
   12380:	62 f1 fd 48 6f dc    	vmovdqa64 %zmm4,%zmm3
   12386:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x580(%rsp)
   1238d:	16 
   1238e:	62 f1 fd 48 6f d4    	vmovdqa64 %zmm4,%zmm2
   12394:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x5c0(%rsp)
   1239b:	17 
   1239c:	62 f1 fd 48 7f 64 24 	vmovdqa64 %zmm4,0x600(%rsp)
   123a3:	18 
   123a4:	0f 1f 40 00          	nopl   0x0(%rax)
   123a8:	c5 fa 6f 04 90       	vmovdqu (%rax,%rdx,4),%xmm0
   123ad:	8b 8c 24 b0 01 00 00 	mov    0x1b0(%rsp),%ecx
   123b4:	c5 f1 ef c9          	vpxor  %xmm1,%xmm1,%xmm1
   123b8:	39 8c 24 b8 01 00 00 	cmp    %ecx,0x1b8(%rsp)
   123bf:	7e 09                	jle    123ca <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x98a>
   123c1:	c5 fa 6f 8c 90 00 04 	vmovdqu 0x400(%rax,%rdx,4),%xmm1
   123c8:	00 00 
   123ca:	48 8b 8c 24 a8 01 00 	mov    0x1a8(%rsp),%rcx
   123d1:	00 
   123d2:	c4 e3 7d 38 c1 01    	vinserti128 $0x1,%xmm1,%ymm0,%ymm0
   123d8:	62 f2 7d 48 30 c0    	vpmovzxbw %ymm0,%zmm0
   123de:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   123e5:	48 8b 8c 24 a0 01 00 	mov    0x1a0(%rsp),%rcx
   123ec:	00 
   123ed:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   123f3:	62 b1 75 48 fe c9    	vpaddd %zmm17,%zmm1,%zmm1
   123f9:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x240(%rsp)
   12400:	09 
   12401:	62 e1 fd 48 6f c9    	vmovdqa64 %zmm1,%zmm17
   12407:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   1240e:	48 8b 8c 24 98 01 00 	mov    0x198(%rsp),%rcx
   12415:	00 
   12416:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1241c:	62 b1 75 48 fe c8    	vpaddd %zmm16,%zmm1,%zmm1
   12422:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x280(%rsp)
   12429:	0a 
   1242a:	62 e1 fd 48 6f c1    	vmovdqa64 %zmm1,%zmm16
   12430:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   12437:	48 8b 8c 24 90 01 00 	mov    0x190(%rsp),%rcx
   1243e:	00 
   1243f:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12445:	62 d1 75 48 fe cf    	vpaddd %zmm15,%zmm1,%zmm1
   1244b:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x2c0(%rsp)
   12452:	0b 
   12453:	62 71 fd 48 6f f9    	vmovdqa64 %zmm1,%zmm15
   12459:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   12460:	62 e1 fd 08 7e d1    	vmovq  %xmm18,%rcx
   12466:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1246c:	62 d1 75 48 fe ce    	vpaddd %zmm14,%zmm1,%zmm1
   12472:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x300(%rsp)
   12479:	0c 
   1247a:	62 71 fd 48 6f f1    	vmovdqa64 %zmm1,%zmm14
   12480:	62 f2 7d 48 58 0c 16 	vpbroadcastd (%rsi,%rdx,1),%zmm1
   12487:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   1248d:	62 d1 75 48 fe cd    	vpaddd %zmm13,%zmm1,%zmm1
   12493:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x340(%rsp)
   1249a:	0d 
   1249b:	62 71 fd 48 6f e9    	vmovdqa64 %zmm1,%zmm13
   124a1:	62 f2 7d 48 58 0c 17 	vpbroadcastd (%rdi,%rdx,1),%zmm1
   124a8:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   124ae:	62 d1 75 48 fe cc    	vpaddd %zmm12,%zmm1,%zmm1
   124b4:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x380(%rsp)
   124bb:	0e 
   124bc:	62 71 fd 48 6f e1    	vmovdqa64 %zmm1,%zmm12
   124c2:	62 d2 7d 48 58 0c 10 	vpbroadcastd (%r8,%rdx,1),%zmm1
   124c9:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   124cf:	62 d1 75 48 fe cb    	vpaddd %zmm11,%zmm1,%zmm1
   124d5:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x3c0(%rsp)
   124dc:	0f 
   124dd:	62 71 fd 48 6f d9    	vmovdqa64 %zmm1,%zmm11
   124e3:	62 d2 7d 48 58 0c 11 	vpbroadcastd (%r9,%rdx,1),%zmm1
   124ea:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   124f0:	62 d1 75 48 fe ca    	vpaddd %zmm10,%zmm1,%zmm1
   124f6:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x400(%rsp)
   124fd:	10 
   124fe:	62 71 fd 48 6f d1    	vmovdqa64 %zmm1,%zmm10
   12504:	62 d2 7d 48 58 0c 12 	vpbroadcastd (%r10,%rdx,1),%zmm1
   1250b:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12511:	62 d1 75 48 fe c9    	vpaddd %zmm9,%zmm1,%zmm1
   12517:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x440(%rsp)
   1251e:	11 
   1251f:	62 71 fd 48 6f c9    	vmovdqa64 %zmm1,%zmm9
   12525:	62 d2 7d 48 58 0c 13 	vpbroadcastd (%r11,%rdx,1),%zmm1
   1252c:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12532:	62 d1 75 48 fe c8    	vpaddd %zmm8,%zmm1,%zmm1
   12538:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x480(%rsp)
   1253f:	12 
   12540:	62 71 fd 48 6f c1    	vmovdqa64 %zmm1,%zmm8
   12546:	62 f2 7d 48 58 0c 13 	vpbroadcastd (%rbx,%rdx,1),%zmm1
   1254d:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12553:	62 f1 75 48 fe cf    	vpaddd %zmm7,%zmm1,%zmm1
   12559:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x4c0(%rsp)
   12560:	13 
   12561:	62 f1 fd 48 6f f9    	vmovdqa64 %zmm1,%zmm7
   12567:	62 d2 7d 48 58 0c 14 	vpbroadcastd (%r12,%rdx,1),%zmm1
   1256e:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12574:	62 f1 75 48 fe ce    	vpaddd %zmm6,%zmm1,%zmm1
   1257a:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x500(%rsp)
   12581:	14 
   12582:	62 f1 fd 48 6f f1    	vmovdqa64 %zmm1,%zmm6
   12588:	62 d2 7d 48 58 4c 15 	vpbroadcastd 0x0(%r13,%rdx,1),%zmm1
   1258f:	00 
   12590:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   12596:	62 f1 75 48 fe cd    	vpaddd %zmm5,%zmm1,%zmm1
   1259c:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x540(%rsp)
   125a3:	15 
   125a4:	62 f1 fd 48 6f e9    	vmovdqa64 %zmm1,%zmm5
   125aa:	62 d2 7d 48 58 0c 16 	vpbroadcastd (%r14,%rdx,1),%zmm1
   125b1:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   125b7:	62 f1 75 48 fe cc    	vpaddd %zmm4,%zmm1,%zmm1
   125bd:	62 f1 fd 48 6f e1    	vmovdqa64 %zmm1,%zmm4
   125c3:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x580(%rsp)
   125ca:	16 
   125cb:	62 d2 7d 48 58 0c 17 	vpbroadcastd (%r15,%rdx,1),%zmm1
   125d2:	62 f1 7d 48 f5 c9    	vpmaddwd %zmm1,%zmm0,%zmm1
   125d8:	62 f1 75 48 fe cb    	vpaddd %zmm3,%zmm1,%zmm1
   125de:	62 f1 fd 48 6f d9    	vmovdqa64 %zmm1,%zmm3
   125e4:	62 f1 fd 48 7f 4c 24 	vmovdqa64 %zmm1,0x5c0(%rsp)
   125eb:	17 
   125ec:	62 f2 7d 48 58 0c 11 	vpbroadcastd (%rcx,%rdx,1),%zmm1
   125f3:	48 83 c2 04          	add    $0x4,%rdx
   125f7:	62 f1 7d 48 f5 c1    	vpmaddwd %zmm1,%zmm0,%zmm0
   125fd:	62 f1 7d 48 fe c2    	vpaddd %zmm2,%zmm0,%zmm0
   12603:	62 f1 fd 48 6f d0    	vmovdqa64 %zmm0,%zmm2
   12609:	62 f1 fd 48 7f 44 24 	vmovdqa64 %zmm0,0x600(%rsp)
   12610:	18 
   12611:	48 81 fa 00 01 00 00 	cmp    $0x100,%rdx
   12618:	0f 85 8a fd ff ff    	jne    123a8 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x968>
   1261e:	8b 84 24 b8 01 00 00 	mov    0x1b8(%rsp),%eax
   12625:	2b 84 24 54 01 00 00 	sub    0x154(%rsp),%eax
   1262c:	89 84 24 10 01 00 00 	mov    %eax,0x110(%rsp)
   12633:	83 f8 0f             	cmp    $0xf,%eax
   12636:	0f 8e 68 04 00 00    	jle    12aa4 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1064>
   1263c:	be ff ff ff ff       	mov    $0xffffffff,%esi
   12641:	b8 ff ff 00 00       	mov    $0xffff,%eax
   12646:	c7 84 24 10 01 00 00 	movl   $0x10,0x110(%rsp)
   1264d:	10 00 00 00 
   12651:	66 89 b4 24 36 01 00 	mov    %si,0x136(%rsp)
   12658:	00 
   12659:	48 8b 9c 24 b8 00 00 	mov    0xb8(%rsp),%rbx
   12660:	00 
   12661:	c5 f8 92 d0          	kmovw  %eax,%k2
   12665:	48 8b 94 24 88 00 00 	mov    0x88(%rsp),%rdx
   1266c:	00 
   1266d:	c5 c9 ef f6          	vpxor  %xmm6,%xmm6,%xmm6
   12671:	48 8b 84 24 90 00 00 	mov    0x90(%rsp),%rax
   12678:	00 
   12679:	48 03 53 38          	add    0x38(%rbx),%rdx
   1267d:	62 f1 7e 4a 6f 32    	vmovdqu32 (%rdx),%zmm6{%k2}
   12683:	48 89 84 24 88 01 00 	mov    %rax,0x188(%rsp)
   1268a:	00 
   1268b:	48 c7 84 24 68 01 00 	movq   $0x0,0x168(%rsp)
   12692:	00 00 00 00 00 
   12697:	62 f1 7d 48 7f 74 24 	vmovdqa32 %zmm6,0xc0(%rsp)
   1269e:	03 
   1269f:	eb 12                	jmp    126b3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc73>
   126a1:	48 83 84 24 68 01 00 	addq   $0x1,0x168(%rsp)
   126a8:	00 01 
   126aa:	48 83 84 24 88 01 00 	addq   $0x18,0x188(%rsp)
   126b1:	00 18 
   126b3:	8b b4 24 68 01 00 00 	mov    0x168(%rsp),%esi
   126ba:	39 b4 24 40 01 00 00 	cmp    %esi,0x140(%rsp)
   126c1:	0f 8e 66 03 00 00    	jle    12a2d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfed>
   126c7:	48 8b bc 24 68 01 00 	mov    0x168(%rsp),%rdi
   126ce:	00 
   126cf:	48 63 b4 24 44 01 00 	movslq 0x144(%rsp),%rsi
   126d6:	00 
   126d7:	62 f1 7d 48 6f 7c 24 	vmovdqa32 0xc0(%rsp),%zmm7
   126de:	03 
   126df:	48 89 f8             	mov    %rdi,%rax
   126e2:	48 89 b4 24 60 01 00 	mov    %rsi,0x160(%rsp)
   126e9:	00 
   126ea:	48 c1 e0 06          	shl    $0x6,%rax
   126ee:	62 f1 75 48 72 74 04 	vpslld $0x1,0x240(%rsp,%rax,1),%zmm1
   126f5:	09 01 
   126f7:	48 8b 84 24 28 01 00 	mov    0x128(%rsp),%rax
   126fe:	00 
   126ff:	62 f1 45 58 fe 04 b8 	vpaddd (%rax,%rdi,4){1to16},%zmm7,%zmm0
   12706:	48 8b 84 24 88 01 00 	mov    0x188(%rsp),%rax
   1270d:	00 
   1270e:	62 f1 7d 48 fa c1    	vpsubd %zmm1,%zmm0,%zmm0
   12714:	c5 fa 10 0d 68 8b 01 	vmovss 0x18b68(%rip),%xmm1        # 2b284 <_fini+0x1264>
   1271b:	00 
   1271c:	48 8b 10             	mov    (%rax),%rdx
   1271f:	48 8b 40 08          	mov    0x8(%rax),%rax
   12723:	62 f1 7c 48 5b c0    	vcvtdq2ps %zmm0,%zmm0
   12729:	48 89 84 24 b8 01 00 	mov    %rax,0x1b8(%rsp)
   12730:	00 
   12731:	48 29 d0             	sub    %rdx,%rax
   12734:	48 c1 f8 03          	sar    $0x3,%rax
   12738:	48 39 c6             	cmp    %rax,%rsi
   1273b:	75 04                	jne    12741 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xd01>
   1273d:	c5 fa 10 0a          	vmovss (%rdx),%xmm1
   12741:	c5 f8 90 8c 24 36 01 	kmovw  0x136(%rsp),%k1
   12748:	00 00 
   1274a:	62 f2 7d 48 18 c9    	vbroadcastss %xmm1,%zmm1
   12750:	62 f1 7c 49 c2 c1 12 	vcmple_oqps %zmm1,%zmm0,%k0{%k1}
   12757:	c5 f8 93 c0          	kmovw  %k0,%eax
   1275b:	89 84 24 78 01 00 00 	mov    %eax,0x178(%rsp)
   12762:	85 c0                	test   %eax,%eax
   12764:	0f 84 37 ff ff ff    	je     126a1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   1276a:	48 63 b4 24 10 01 00 	movslq 0x110(%rsp),%rsi
   12771:	00 
   12772:	48 8d bc 24 c8 01 00 	lea    0x1c8(%rsp),%rdi
   12779:	00 
   1277a:	48 c7 84 24 b8 01 00 	movq   $0x0,0x1b8(%rsp)
   12781:	00 00 00 00 00 
   12786:	48 89 bc 24 38 01 00 	mov    %rdi,0x138(%rsp)
   1278d:	00 
   1278e:	48 89 b4 24 70 01 00 	mov    %rsi,0x170(%rsp)
   12795:	00 
   12796:	62 f1 7c 48 29 44 24 	vmovaps %zmm0,0x200(%rsp)
   1279d:	08 
   1279e:	85 f6                	test   %esi,%esi
   127a0:	0f 8e fb fe ff ff    	jle    126a1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   127a6:	66 2e 0f 1f 84 00 00 	cs nopw 0x0(%rax,%rax,1)
   127ad:	00 00 00 
   127b0:	8b 84 24 78 01 00 00 	mov    0x178(%rsp),%eax
   127b7:	48 8b bc 24 b8 01 00 	mov    0x1b8(%rsp),%rdi
   127be:	00 
   127bf:	0f a3 f8             	bt     %edi,%eax
   127c2:	0f 83 05 01 00 00    	jae    128cd <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   127c8:	48 8b 9c 24 88 01 00 	mov    0x188(%rsp),%rbx
   127cf:	00 
   127d0:	8b 84 24 54 01 00 00 	mov    0x154(%rsp),%eax
   127d7:	c5 fa 10 84 bc 00 02 	vmovss 0x200(%rsp,%rdi,4),%xmm0
   127de:	00 00 
   127e0:	48 8b 73 08          	mov    0x8(%rbx),%rsi
   127e4:	01 f8                	add    %edi,%eax
   127e6:	4c 8b 33             	mov    (%rbx),%r14
   127e9:	89 84 24 cc 01 00 00 	mov    %eax,0x1cc(%rsp)
   127f0:	c5 fa 11 84 24 c8 01 	vmovss %xmm0,0x1c8(%rsp)
   127f7:	00 00 
   127f9:	48 89 f0             	mov    %rsi,%rax
   127fc:	4c 29 f0             	sub    %r14,%rax
   127ff:	48 c1 f8 03          	sar    $0x3,%rax
   12803:	48 39 84 24 60 01 00 	cmp    %rax,0x160(%rsp)
   1280a:	00 
   1280b:	0f 86 e0 00 00 00    	jbe    128f1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xeb1>
   12811:	48 3b 73 10          	cmp    0x10(%rbx),%rsi
   12815:	0f 84 f3 01 00 00    	je     12a0e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfce>
   1281b:	48 8b 84 24 c8 01 00 	mov    0x1c8(%rsp),%rax
   12822:	00 
   12823:	48 83 c6 08          	add    $0x8,%rsi
   12827:	48 89 46 f8          	mov    %rax,-0x8(%rsi)
   1282b:	48 89 73 08          	mov    %rsi,0x8(%rbx)
   1282f:	c5 fa 10 46 f8       	vmovss -0x8(%rsi),%xmm0
   12834:	8b 56 fc             	mov    -0x4(%rsi),%edx
   12837:	4c 29 f6             	sub    %r14,%rsi
   1283a:	48 89 f0             	mov    %rsi,%rax
   1283d:	48 c1 f8 03          	sar    $0x3,%rax
   12841:	89 94 24 d4 01 00 00 	mov    %edx,0x1d4(%rsp)
   12848:	c5 fa 11 84 24 d0 01 	vmovss %xmm0,0x1d0(%rsp)
   1284f:	00 00 
   12851:	4c 8d 60 ff          	lea    -0x1(%rax),%r12
   12855:	48 83 e8 02          	sub    $0x2,%rax
   12859:	48 89 c3             	mov    %rax,%rbx
   1285c:	48 c1 eb 3f          	shr    $0x3f,%rbx
   12860:	48 01 c3             	add    %rax,%rbx
   12863:	48 d1 fb             	sar    %rbx
   12866:	4d 85 e4             	test   %r12,%r12
   12869:	0f 8e 2b 02 00 00    	jle    12a9a <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x105a>
   1286f:	4c 8d bc 24 d0 01 00 	lea    0x1d0(%rsp),%r15
   12876:	00 
   12877:	c5 f8 77             	vzeroupper 
   1287a:	eb 2b                	jmp    128a7 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe67>
   1287c:	0f 1f 40 00          	nopl   0x0(%rax)
   12880:	49 8b 55 00          	mov    0x0(%r13),%rdx
   12884:	49 89 dc             	mov    %rbx,%r12
   12887:	48 89 10             	mov    %rdx,(%rax)
   1288a:	48 8d 53 ff          	lea    -0x1(%rbx),%rdx
   1288e:	48 89 d0             	mov    %rdx,%rax
   12891:	48 c1 e8 3f          	shr    $0x3f,%rax
   12895:	48 01 d0             	add    %rdx,%rax
   12898:	48 d1 f8             	sar    %rax
   1289b:	48 85 db             	test   %rbx,%rbx
   1289e:	0f 8e 4f 01 00 00    	jle    129f3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfb3>
   128a4:	48 89 c3             	mov    %rax,%rbx
   128a7:	4d 8d 2c de          	lea    (%r14,%rbx,8),%r13
   128ab:	4c 89 fe             	mov    %r15,%rsi
   128ae:	4c 89 ef             	mov    %r13,%rdi
   128b1:	e8 ca 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   128b6:	41 89 c0             	mov    %eax,%r8d
   128b9:	4b 8d 04 e6          	lea    (%r14,%r12,8),%rax
   128bd:	45 84 c0             	test   %r8b,%r8b
   128c0:	75 be                	jne    12880 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe40>
   128c2:	48 8b 94 24 d0 01 00 	mov    0x1d0(%rsp),%rdx
   128c9:	00 
   128ca:	48 89 10             	mov    %rdx,(%rax)
   128cd:	48 83 84 24 b8 01 00 	addq   $0x1,0x1b8(%rsp)
   128d4:	00 01 
   128d6:	48 8b 84 24 b8 01 00 	mov    0x1b8(%rsp),%rax
   128dd:	00 
   128de:	48 39 84 24 70 01 00 	cmp    %rax,0x170(%rsp)
   128e5:	00 
   128e6:	0f 85 c4 fe ff ff    	jne    127b0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xd70>
   128ec:	e9 b0 fd ff ff       	jmp    126a1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc61>
   128f1:	48 8b bc 24 38 01 00 	mov    0x138(%rsp),%rdi
   128f8:	00 
   128f9:	4c 89 f6             	mov    %r14,%rsi
   128fc:	c5 f8 77             	vzeroupper 
   128ff:	e8 7c 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   12904:	84 c0                	test   %al,%al
   12906:	74 c5                	je     128cd <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   12908:	48 8b b4 24 88 01 00 	mov    0x188(%rsp),%rsi
   1290f:	00 
   12910:	48 8b 84 24 c8 01 00 	mov    0x1c8(%rsp),%rax
   12917:	00 
   12918:	48 8b 7e 08          	mov    0x8(%rsi),%rdi
   1291c:	48 89 84 24 d8 01 00 	mov    %rax,0x1d8(%rsp)
   12923:	00 
   12924:	48 8b 06             	mov    (%rsi),%rax
   12927:	48 89 f9             	mov    %rdi,%rcx
   1292a:	48 89 bc 24 80 01 00 	mov    %rdi,0x180(%rsp)
   12931:	00 
   12932:	48 29 c1             	sub    %rax,%rcx
   12935:	48 89 ca             	mov    %rcx,%rdx
   12938:	48 c1 fa 03          	sar    $0x3,%rdx
   1293c:	48 83 f9 08          	cmp    $0x8,%rcx
   12940:	0f 86 80 01 00 00    	jbe    12ac6 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1086>
   12946:	41 bd 01 00 00 00    	mov    $0x1,%r13d
   1294c:	45 31 ff             	xor    %r15d,%r15d
   1294f:	eb 5e                	jmp    129af <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf6f>
   12951:	0f 1f 80 00 00 00 00 	nopl   0x0(%rax)
   12958:	4d 89 ec             	mov    %r13,%r12
   1295b:	48 8b bc 24 58 01 00 	mov    0x158(%rsp),%rdi
   12962:	00 
   12963:	48 8d 34 18          	lea    (%rax,%rbx,1),%rsi
   12967:	e8 14 0b ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   1296c:	48 8b bc 24 88 01 00 	mov    0x188(%rsp),%rdi
   12973:	00 
   12974:	41 89 c0             	mov    %eax,%r8d
   12977:	48 8b 07             	mov    (%rdi),%rax
   1297a:	4a 8d 14 f8          	lea    (%rax,%r15,8),%rdx
   1297e:	45 84 c0             	test   %r8b,%r8b
   12981:	74 7b                	je     129fe <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfbe>
   12983:	48 01 c3             	add    %rax,%rbx
   12986:	48 8b 77 08          	mov    0x8(%rdi),%rsi
   1298a:	4f 8d 6c 24 01       	lea    0x1(%r12,%r12,1),%r13
   1298f:	48 8b 0b             	mov    (%rbx),%rcx
   12992:	48 89 b4 24 80 01 00 	mov    %rsi,0x180(%rsp)
   12999:	00 
   1299a:	48 89 0a             	mov    %rcx,(%rdx)
   1299d:	48 89 f2             	mov    %rsi,%rdx
   129a0:	48 29 c2             	sub    %rax,%rdx
   129a3:	48 c1 fa 03          	sar    $0x3,%rdx
   129a7:	4c 39 ea             	cmp    %r13,%rdx
   129aa:	76 4f                	jbe    129fb <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xfbb>
   129ac:	4d 89 e7             	mov    %r12,%r15
   129af:	4d 8d 77 01          	lea    0x1(%r15),%r14
   129b3:	4a 8d 1c ed 00 00 00 	lea    0x0(,%r13,8),%rbx
   129ba:	00 
   129bb:	4f 8d 24 36          	lea    (%r14,%r14,1),%r12
   129bf:	49 39 d4             	cmp    %rdx,%r12
   129c2:	73 94                	jae    12958 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf18>
   129c4:	49 c1 e6 04          	shl    $0x4,%r14
   129c8:	48 8d 3c 18          	lea    (%rax,%rbx,1),%rdi
   129cc:	4a 8d 34 30          	lea    (%rax,%r14,1),%rsi
   129d0:	e8 ab 0a ff ff       	call   3480 <less_hit(Hit const&, Hit const&)@plt>
   129d5:	41 89 c0             	mov    %eax,%r8d
   129d8:	48 8b 84 24 88 01 00 	mov    0x188(%rsp),%rax
   129df:	00 
   129e0:	45 84 c0             	test   %r8b,%r8b
   129e3:	48 8b 00             	mov    (%rax),%rax
   129e6:	49 0f 45 de          	cmovne %r14,%rbx
   129ea:	4d 0f 44 e5          	cmove  %r13,%r12
   129ee:	e9 68 ff ff ff       	jmp    1295b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xf1b>
   129f3:	4c 89 e8             	mov    %r13,%rax
   129f6:	e9 c7 fe ff ff       	jmp    128c2 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe82>
   129fb:	48 89 da             	mov    %rbx,%rdx
   129fe:	48 8b 84 24 d8 01 00 	mov    0x1d8(%rsp),%rax
   12a05:	00 
   12a06:	48 89 02             	mov    %rax,(%rdx)
   12a09:	e9 bf fe ff ff       	jmp    128cd <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   12a0e:	48 8b 94 24 38 01 00 	mov    0x138(%rsp),%rdx
   12a15:	00 
   12a16:	48 89 df             	mov    %rbx,%rdi
   12a19:	c5 f8 77             	vzeroupper 
   12a1c:	e8 1f 0d ff ff       	call   3740 <void std::vector<Hit, std::allocator<Hit> >::_M_realloc_insert<Hit const&>(__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, Hit const&)@plt>
   12a21:	4c 8b 33             	mov    (%rbx),%r14
   12a24:	48 8b 73 08          	mov    0x8(%rbx),%rsi
   12a28:	e9 02 fe ff ff       	jmp    1282f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xdef>
   12a2d:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   12a34:	00 
   12a35:	8b bc 24 04 01 00 00 	mov    0x104(%rsp),%edi
   12a3c:	83 84 24 54 01 00 00 	addl   $0x10,0x154(%rsp)
   12a43:	10 
   12a44:	8b b4 24 54 01 00 00 	mov    0x154(%rsp),%esi
   12a4b:	8b 00                	mov    (%rax),%eax
   12a4d:	83 84 24 b0 01 00 00 	addl   $0x10,0x1b0(%rsp)
   12a54:	10 
   12a55:	48 83 84 24 88 00 00 	addq   $0x40,0x88(%rsp)
   12a5c:	00 40 
   12a5e:	39 f8                	cmp    %edi,%eax
   12a60:	0f 4e f8             	cmovle %eax,%edi
   12a63:	39 fe                	cmp    %edi,%esi
   12a65:	0f 8c f3 f7 ff ff    	jl     1225e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x81e>
   12a6b:	83 84 24 50 01 00 00 	addl   $0x10,0x150(%rsp)
   12a72:	10 
   12a73:	8b 9c 24 50 01 00 00 	mov    0x150(%rsp),%ebx
   12a7a:	39 5c 24 74          	cmp    %ebx,0x74(%rsp)
   12a7e:	74 59                	je     12ad9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1099>
   12a80:	48 81 84 24 90 00 00 	addq   $0x180,0x90(%rsp)
   12a87:	00 80 01 00 00 
   12a8c:	48 83 84 24 28 01 00 	addq   $0x40,0x128(%rsp)
   12a93:	00 40 
   12a95:	e9 e3 f4 ff ff       	jmp    11f7d <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x53d>
   12a9a:	49 8d 44 36 f8       	lea    -0x8(%r14,%rsi,1),%rax
   12a9f:	e9 1e fe ff ff       	jmp    128c2 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe82>
   12aa4:	0f b6 8c 24 10 01 00 	movzbl 0x110(%rsp),%ecx
   12aab:	00 
   12aac:	b8 01 00 00 00       	mov    $0x1,%eax
   12ab1:	d3 e0                	shl    %cl,%eax
   12ab3:	83 e8 01             	sub    $0x1,%eax
   12ab6:	66 89 84 24 36 01 00 	mov    %ax,0x136(%rsp)
   12abd:	00 
   12abe:	0f b7 c0             	movzwl %ax,%eax
   12ac1:	e9 93 fb ff ff       	jmp    12659 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xc19>
   12ac6:	48 89 c2             	mov    %rax,%rdx
   12ac9:	48 8b 84 24 d8 01 00 	mov    0x1d8(%rsp),%rax
   12ad0:	00 
   12ad1:	48 89 02             	mov    %rax,(%rdx)
   12ad4:	e9 f4 fd ff ff       	jmp    128cd <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xe8d>
   12ad9:	48 8b 7c 24 68       	mov    0x68(%rsp),%rdi
   12ade:	48 01 bc 24 80 00 00 	add    %rdi,0x80(%rsp)
   12ae5:	00 
   12ae6:	3b 84 24 04 01 00 00 	cmp    0x104(%rsp),%eax
   12aed:	0f 8f 16 f4 ff ff    	jg     11f09 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x4c9>
   12af3:	8b 94 24 14 01 00 00 	mov    0x114(%rsp),%edx
   12afa:	85 d2                	test   %edx,%edx
   12afc:	0f 8e ed 03 00 00    	jle    12eef <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14af>
   12b02:	48 63 84 24 44 01 00 	movslq 0x144(%rsp),%rax
   12b09:	00 
   12b0a:	48 8b 9c 24 48 01 00 	mov    0x148(%rsp),%rbx
   12b11:	00 
   12b12:	45 31 e4             	xor    %r12d,%r12d
   12b15:	4c 8b b4 24 a0 00 00 	mov    0xa0(%rsp),%r14
   12b1c:	00 
   12b1d:	4c 8b bc 24 98 00 00 	mov    0x98(%rsp),%r15
   12b24:	00 
   12b25:	48 89 c6             	mov    %rax,%rsi
   12b28:	48 89 84 24 a0 01 00 	mov    %rax,0x1a0(%rsp)
   12b2f:	00 
   12b30:	48 c1 e0 02          	shl    $0x2,%rax
   12b34:	49 89 dd             	mov    %rbx,%r13
   12b37:	48 89 84 24 b0 01 00 	mov    %rax,0x1b0(%rsp)
   12b3e:	00 
   12b3f:	8b 84 24 14 01 00 00 	mov    0x114(%rsp),%eax
   12b46:	48 8d 04 40          	lea    (%rax,%rax,2),%rax
   12b4a:	48 8d 04 c3          	lea    (%rbx,%rax,8),%rax
   12b4e:	8d 5e ff             	lea    -0x1(%rsi),%ebx
   12b51:	48 89 84 24 80 01 00 	mov    %rax,0x180(%rsp)
   12b58:	00 
   12b59:	89 f0                	mov    %esi,%eax
   12b5b:	48 8d 3c c5 fc ff ff 	lea    -0x4(,%rax,8),%rdi
   12b62:	ff 
   12b63:	48 8d 0c 85 00 00 00 	lea    0x0(,%rax,4),%rcx
   12b6a:	00 
   12b6b:	48 c1 e0 03          	shl    $0x3,%rax
   12b6f:	48 89 84 24 70 01 00 	mov    %rax,0x170(%rsp)
   12b76:	00 
   12b77:	89 d8                	mov    %ebx,%eax
   12b79:	c1 e8 04             	shr    $0x4,%eax
   12b7c:	48 89 bc 24 68 01 00 	mov    %rdi,0x168(%rsp)
   12b83:	00 
   12b84:	83 e8 01             	sub    $0x1,%eax
   12b87:	48 89 8c 24 78 01 00 	mov    %rcx,0x178(%rsp)
   12b8e:	00 
   12b8f:	48 83 c0 01          	add    $0x1,%rax
   12b93:	48 c1 e0 06          	shl    $0x6,%rax
   12b97:	48 89 84 24 88 01 00 	mov    %rax,0x188(%rsp)
   12b9e:	00 
   12b9f:	89 d8                	mov    %ebx,%eax
   12ba1:	83 e0 f0             	and    $0xfffffff0,%eax
   12ba4:	89 84 24 a8 01 00 00 	mov    %eax,0x1a8(%rsp)
   12bab:	49 8b 45 08          	mov    0x8(%r13),%rax
   12baf:	49 8b 75 00          	mov    0x0(%r13),%rsi
   12bb3:	48 89 c2             	mov    %rax,%rdx
   12bb6:	48 83 e8 08          	sub    $0x8,%rax
   12bba:	48 89 b4 24 98 01 00 	mov    %rsi,0x198(%rsp)
   12bc1:	00 
   12bc2:	48 29 f2             	sub    %rsi,%rdx
   12bc5:	48 89 84 24 b8 01 00 	mov    %rax,0x1b8(%rsp)
   12bcc:	00 
   12bcd:	48 83 fa 08          	cmp    $0x8,%rdx
   12bd1:	7e 53                	jle    12c26 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x11e6>
   12bd3:	c5 f8 77             	vzeroupper 
   12bd6:	48 8b bc 24 98 01 00 	mov    0x198(%rsp),%rdi
   12bdd:	00 
   12bde:	48 8b b4 24 b8 01 00 	mov    0x1b8(%rsp),%rsi
   12be5:	00 
   12be6:	4c 8b 05 fb b3 01 00 	mov    0x1b3fb(%rip),%r8        # 2dfe8 <less_hit(Hit const&, Hit const&)@@Base+0x292a8>
   12bed:	48 8b 07             	mov    (%rdi),%rax
   12bf0:	48 8b 0e             	mov    (%rsi),%rcx
   12bf3:	48 89 06             	mov    %rax,(%rsi)
   12bf6:	48 89 f0             	mov    %rsi,%rax
   12bf9:	31 f6                	xor    %esi,%esi
   12bfb:	48 29 f8             	sub    %rdi,%rax
   12bfe:	48 89 c2             	mov    %rax,%rdx
   12c01:	48 89 84 24 90 01 00 	mov    %rax,0x190(%rsp)
   12c08:	00 
   12c09:	48 c1 fa 03          	sar    $0x3,%rdx
   12c0d:	e8 1e 0a ff ff       	call   3630 <void std::__adjust_heap<__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, long, Hit, __gnu_cxx::__ops::_Iter_comp_iter<bool (*)(Hit const&, Hit const&)> >(__gnu_cxx::__normal_iterator<Hit*, std::vector<Hit, std::allocator<Hit> > >, long, long, Hit, __gnu_cxx::__ops::_Iter_comp_iter<bool (*)(Hit const&, Hit const&)>)@plt>
   12c12:	48 83 ac 24 b8 01 00 	subq   $0x8,0x1b8(%rsp)
   12c19:	00 08 
   12c1b:	48 83 bc 24 90 01 00 	cmpq   $0x8,0x190(%rsp)
   12c22:	00 08 
   12c24:	7f b0                	jg     12bd6 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1196>
   12c26:	8b 84 24 44 01 00 00 	mov    0x144(%rsp),%eax
   12c2d:	85 c0                	test   %eax,%eax
   12c2f:	0f 8e 90 02 00 00    	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12c35:	49 8b 55 00          	mov    0x0(%r13),%rdx
   12c39:	48 8b b4 24 78 01 00 	mov    0x178(%rsp),%rsi
   12c40:	00 
   12c41:	48 8b bc 24 70 01 00 	mov    0x170(%rsp),%rdi
   12c48:	00 
   12c49:	49 8d 0c 37          	lea    (%r15,%rsi,1),%rcx
   12c4d:	48 8d 42 04          	lea    0x4(%rdx),%rax
   12c51:	48 39 c1             	cmp    %rax,%rcx
   12c54:	48 8d 0c 3a          	lea    (%rdx,%rdi,1),%rcx
   12c58:	0f 96 c0             	setbe  %al
   12c5b:	49 39 cf             	cmp    %rcx,%r15
   12c5e:	0f 93 c1             	setae  %cl
   12c61:	09 c8                	or     %ecx,%eax
   12c63:	49 8d 0c 36          	lea    (%r14,%rsi,1),%rcx
   12c67:	48 8b b4 24 68 01 00 	mov    0x168(%rsp),%rsi
   12c6e:	00 
   12c6f:	48 39 ca             	cmp    %rcx,%rdx
   12c72:	0f 93 c1             	setae  %cl
   12c75:	48 01 d6             	add    %rdx,%rsi
   12c78:	49 39 f6             	cmp    %rsi,%r14
   12c7b:	40 0f 93 c6          	setae  %sil
   12c7f:	09 f1                	or     %esi,%ecx
   12c81:	21 c8                	and    %ecx,%eax
   12c83:	83 fb 07             	cmp    $0x7,%ebx
   12c86:	0f 97 c1             	seta   %cl
   12c89:	84 c8                	test   %cl,%al
   12c8b:	0f 84 4b 03 00 00    	je     12fdc <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x159c>
   12c91:	49 8d 4e 04          	lea    0x4(%r14),%rcx
   12c95:	4c 89 f8             	mov    %r15,%rax
   12c98:	48 29 c8             	sub    %rcx,%rax
   12c9b:	48 83 f8 38          	cmp    $0x38,%rax
   12c9f:	0f 86 37 03 00 00    	jbe    12fdc <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x159c>
   12ca5:	83 fb 0f             	cmp    $0xf,%ebx
   12ca8:	0f 86 cd 03 00 00    	jbe    1307b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x163b>
   12cae:	31 c0                	xor    %eax,%eax
   12cb0:	62 f1 7c 48 10 04 42 	vmovups (%rdx,%rax,2),%zmm0
   12cb7:	62 f1 7d 48 6f 25 3f 	vmovdqa32 0x1853f(%rip),%zmm4        # 2b200 <_fini+0x11e0>
   12cbe:	85 01 00 
   12cc1:	62 f2 5d 48 7f 44 42 	vpermt2ps 0x40(%rdx,%rax,2),%zmm4,%zmm0
   12cc8:	01 
   12cc9:	62 d1 7c 48 11 04 06 	vmovups %zmm0,(%r14,%rax,1)
   12cd0:	62 f1 7e 48 6f 84 42 	vmovdqu32 0x4(%rdx,%rax,2),%zmm0
   12cd7:	04 00 00 00 
   12cdb:	62 f2 5d 48 7e 84 42 	vpermt2d 0x44(%rdx,%rax,2),%zmm4,%zmm0
   12ce2:	44 00 00 00 
   12ce6:	62 d1 7e 48 7f 04 07 	vmovdqu32 %zmm0,(%r15,%rax,1)
   12ced:	48 83 c0 40          	add    $0x40,%rax
   12cf1:	48 39 84 24 88 01 00 	cmp    %rax,0x188(%rsp)
   12cf8:	00 
   12cf9:	75 b5                	jne    12cb0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1270>
   12cfb:	8b b4 24 a8 01 00 00 	mov    0x1a8(%rsp),%esi
   12d02:	89 d9                	mov    %ebx,%ecx
   12d04:	29 f1                	sub    %esi,%ecx
   12d06:	89 f0                	mov    %esi,%eax
   12d08:	83 f9 07             	cmp    $0x7,%ecx
   12d0b:	0f 86 53 03 00 00    	jbe    13064 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1624>
   12d11:	48 8d 3c c5 00 00 00 	lea    0x0(,%rax,8),%rdi
   12d18:	00 
   12d19:	4c 8b 9c 24 a0 00 00 	mov    0xa0(%rsp),%r11
   12d20:	00 
   12d21:	4c 01 e0             	add    %r12,%rax
   12d24:	4c 8d 04 3a          	lea    (%rdx,%rdi,1),%r8
   12d28:	48 8d 7c 3a 04       	lea    0x4(%rdx,%rdi,1),%rdi
   12d2d:	c4 c1 7c 10 30       	vmovups (%r8),%ymm6
   12d32:	c4 c1 4c c6 40 20 88 	vshufps $0x88,0x20(%r8),%ymm6,%ymm0
   12d39:	c4 e3 7d 06 c8 03    	vperm2f128 $0x3,%ymm0,%ymm0,%ymm1
   12d3f:	c5 fc c6 d1 44       	vshufps $0x44,%ymm1,%ymm0,%ymm2
   12d44:	c5 fc c6 c9 ee       	vshufps $0xee,%ymm1,%ymm0,%ymm1
   12d49:	c4 e3 6d 18 c1 01    	vinsertf128 $0x1,%xmm1,%ymm2,%ymm0
   12d4f:	c5 fe 6f 57 20       	vmovdqu 0x20(%rdi),%ymm2
   12d54:	c4 c1 7c 11 04 83    	vmovups %ymm0,(%r11,%rax,4)
   12d5a:	c5 fe 6f 07          	vmovdqu (%rdi),%ymm0
   12d5e:	48 8b bc 24 98 00 00 	mov    0x98(%rsp),%rdi
   12d65:	00 
   12d66:	c4 e3 7d 46 ca 20    	vperm2i128 $0x20,%ymm2,%ymm0,%ymm1
   12d6c:	c4 e3 7d 46 c2 31    	vperm2i128 $0x31,%ymm2,%ymm0,%ymm0
   12d72:	49 89 f9             	mov    %rdi,%r9
   12d75:	c5 fd 70 c9 d8       	vpshufd $0xd8,%ymm1,%ymm1
   12d7a:	c5 fd 70 c0 d8       	vpshufd $0xd8,%ymm0,%ymm0
   12d7f:	c5 f5 6c c0          	vpunpcklqdq %ymm0,%ymm1,%ymm0
   12d83:	c5 fe 7f 04 87       	vmovdqu %ymm0,(%rdi,%rax,4)
   12d88:	89 c8                	mov    %ecx,%eax
   12d8a:	83 e0 f8             	and    $0xfffffff8,%eax
   12d8d:	01 f0                	add    %esi,%eax
   12d8f:	48 63 f0             	movslq %eax,%rsi
   12d92:	44 8b 94 24 44 01 00 	mov    0x144(%rsp),%r10d
   12d99:	00 
   12d9a:	48 8d 0c f5 00 00 00 	lea    0x0(,%rsi,8),%rcx
   12da1:	00 
   12da2:	4c 01 e6             	add    %r12,%rsi
   12da5:	48 8d 3c 0a          	lea    (%rdx,%rcx,1),%rdi
   12da9:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12dad:	8b 7f 04             	mov    0x4(%rdi),%edi
   12db0:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12db6:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12dba:	8d 70 01             	lea    0x1(%rax),%esi
   12dbd:	41 39 f2             	cmp    %esi,%r10d
   12dc0:	0f 8e ff 00 00 00    	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12dc6:	48 8d 7c 0a 08       	lea    0x8(%rdx,%rcx,1),%rdi
   12dcb:	48 63 f6             	movslq %esi,%rsi
   12dce:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12dd2:	8b 7f 04             	mov    0x4(%rdi),%edi
   12dd5:	4c 01 e6             	add    %r12,%rsi
   12dd8:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12dde:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12de2:	8d 70 02             	lea    0x2(%rax),%esi
   12de5:	44 39 d6             	cmp    %r10d,%esi
   12de8:	0f 8d d7 00 00 00    	jge    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12dee:	48 8d 7c 0a 10       	lea    0x10(%rdx,%rcx,1),%rdi
   12df3:	48 63 f6             	movslq %esi,%rsi
   12df6:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12dfa:	8b 7f 04             	mov    0x4(%rdi),%edi
   12dfd:	4c 01 e6             	add    %r12,%rsi
   12e00:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e06:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e0a:	8d 70 03             	lea    0x3(%rax),%esi
   12e0d:	41 39 f2             	cmp    %esi,%r10d
   12e10:	0f 8e af 00 00 00    	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e16:	48 8d 7c 0a 18       	lea    0x18(%rdx,%rcx,1),%rdi
   12e1b:	48 63 f6             	movslq %esi,%rsi
   12e1e:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e22:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e25:	4c 01 e6             	add    %r12,%rsi
   12e28:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e2e:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e32:	8d 70 04             	lea    0x4(%rax),%esi
   12e35:	41 39 f2             	cmp    %esi,%r10d
   12e38:	0f 8e 87 00 00 00    	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e3e:	48 8d 7c 0a 20       	lea    0x20(%rdx,%rcx,1),%rdi
   12e43:	48 63 f6             	movslq %esi,%rsi
   12e46:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e4a:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e4d:	4c 01 e6             	add    %r12,%rsi
   12e50:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e56:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e5a:	8d 70 05             	lea    0x5(%rax),%esi
   12e5d:	41 39 f2             	cmp    %esi,%r10d
   12e60:	7e 63                	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e62:	48 8d 7c 0a 28       	lea    0x28(%rdx,%rcx,1),%rdi
   12e67:	48 63 f6             	movslq %esi,%rsi
   12e6a:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e6e:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e71:	4c 01 e6             	add    %r12,%rsi
   12e74:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12e7a:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12e7e:	8d 70 06             	lea    0x6(%rax),%esi
   12e81:	41 39 f2             	cmp    %esi,%r10d
   12e84:	7e 3f                	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12e86:	48 8d 7c 0a 30       	lea    0x30(%rdx,%rcx,1),%rdi
   12e8b:	48 63 f6             	movslq %esi,%rsi
   12e8e:	83 c0 07             	add    $0x7,%eax
   12e91:	c5 fa 10 07          	vmovss (%rdi),%xmm0
   12e95:	8b 7f 04             	mov    0x4(%rdi),%edi
   12e98:	4c 01 e6             	add    %r12,%rsi
   12e9b:	c4 c1 7a 11 04 b3    	vmovss %xmm0,(%r11,%rsi,4)
   12ea1:	41 89 3c b1          	mov    %edi,(%r9,%rsi,4)
   12ea5:	41 39 c2             	cmp    %eax,%r10d
   12ea8:	7e 1b                	jle    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   12eaa:	48 8d 54 0a 38       	lea    0x38(%rdx,%rcx,1),%rdx
   12eaf:	48 98                	cltq   
   12eb1:	c5 fa 10 02          	vmovss (%rdx),%xmm0
   12eb5:	8b 52 04             	mov    0x4(%rdx),%edx
   12eb8:	4c 01 e0             	add    %r12,%rax
   12ebb:	c4 c1 7a 11 04 83    	vmovss %xmm0,(%r11,%rax,4)
   12ec1:	41 89 14 81          	mov    %edx,(%r9,%rax,4)
   12ec5:	49 83 c5 18          	add    $0x18,%r13
   12ec9:	4c 03 a4 24 a0 01 00 	add    0x1a0(%rsp),%r12
   12ed0:	00 
   12ed1:	4c 03 b4 24 b0 01 00 	add    0x1b0(%rsp),%r14
   12ed8:	00 
   12ed9:	4c 03 bc 24 b0 01 00 	add    0x1b0(%rsp),%r15
   12ee0:	00 
   12ee1:	4c 39 ac 24 80 01 00 	cmp    %r13,0x180(%rsp)
   12ee8:	00 
   12ee9:	0f 85 bc fc ff ff    	jne    12bab <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x116b>
   12eef:	48 8b 84 24 48 01 00 	mov    0x148(%rsp),%rax
   12ef6:	00 
   12ef7:	48 89 c3             	mov    %rax,%rbx
   12efa:	48 39 84 24 20 01 00 	cmp    %rax,0x120(%rsp)
   12f01:	00 
   12f02:	0f 84 a9 01 00 00    	je     130b1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1671>
   12f08:	c5 f8 77             	vzeroupper 
   12f0b:	48 8b 3b             	mov    (%rbx),%rdi
   12f0e:	48 85 ff             	test   %rdi,%rdi
   12f11:	0f 84 9f 00 00 00    	je     12fb6 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1576>
   12f17:	48 8b 73 10          	mov    0x10(%rbx),%rsi
   12f1b:	48 83 c3 18          	add    $0x18,%rbx
   12f1f:	48 29 fe             	sub    %rdi,%rsi
   12f22:	e8 39 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f27:	48 39 9c 24 20 01 00 	cmp    %rbx,0x120(%rsp)
   12f2e:	00 
   12f2f:	75 da                	jne    12f0b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14cb>
   12f31:	48 83 bc 24 48 01 00 	cmpq   $0x0,0x148(%rsp)
   12f38:	00 00 
   12f3a:	74 18                	je     12f54 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1514>
   12f3c:	48 8b b4 24 20 01 00 	mov    0x120(%rsp),%rsi
   12f43:	00 
   12f44:	48 8b bc 24 48 01 00 	mov    0x148(%rsp),%rdi
   12f4b:	00 
   12f4c:	48 29 fe             	sub    %rdi,%rsi
   12f4f:	e8 0c 07 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f54:	48 8b bc 24 18 01 00 	mov    0x118(%rsp),%rdi
   12f5b:	00 
   12f5c:	48 85 ff             	test   %rdi,%rdi
   12f5f:	74 10                	je     12f71 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1531>
   12f61:	48 8b b4 24 a8 00 00 	mov    0xa8(%rsp),%rsi
   12f68:	00 
   12f69:	48 29 fe             	sub    %rdi,%rsi
   12f6c:	e8 ef 06 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f71:	48 8b bc 24 08 01 00 	mov    0x108(%rsp),%rdi
   12f78:	00 
   12f79:	48 85 ff             	test   %rdi,%rdi
   12f7c:	74 10                	je     12f8e <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x154e>
   12f7e:	48 8b b4 24 b0 00 00 	mov    0xb0(%rsp),%rsi
   12f85:	00 
   12f86:	48 29 fe             	sub    %rdi,%rsi
   12f89:	e8 d2 06 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   12f8e:	48 8b 84 24 78 06 00 	mov    0x678(%rsp),%rax
   12f95:	00 
   12f96:	64 48 2b 04 25 28 00 	sub    %fs:0x28,%rax
   12f9d:	00 00 
   12f9f:	0f 85 14 01 00 00    	jne    130b9 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1679>
   12fa5:	48 8d 65 d8          	lea    -0x28(%rbp),%rsp
   12fa9:	31 c0                	xor    %eax,%eax
   12fab:	5b                   	pop    %rbx
   12fac:	41 5c                	pop    %r12
   12fae:	41 5d                	pop    %r13
   12fb0:	41 5e                	pop    %r14
   12fb2:	41 5f                	pop    %r15
   12fb4:	5d                   	pop    %rbp
   12fb5:	c3                   	ret    
   12fb6:	48 83 c3 18          	add    $0x18,%rbx
   12fba:	48 3b 9c 24 20 01 00 	cmp    0x120(%rsp),%rbx
   12fc1:	00 
   12fc2:	0f 85 43 ff ff ff    	jne    12f0b <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14cb>
   12fc8:	48 83 bc 24 48 01 00 	cmpq   $0x0,0x148(%rsp)
   12fcf:	00 00 
   12fd1:	0f 85 65 ff ff ff    	jne    12f3c <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14fc>
   12fd7:	e9 78 ff ff ff       	jmp    12f54 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1514>
   12fdc:	89 d9                	mov    %ebx,%ecx
   12fde:	31 c0                	xor    %eax,%eax
   12fe0:	c5 fa 10 04 c2       	vmovss (%rdx,%rax,8),%xmm0
   12fe5:	8b 74 c2 04          	mov    0x4(%rdx,%rax,8),%esi
   12fe9:	c4 c1 7a 11 04 86    	vmovss %xmm0,(%r14,%rax,4)
   12fef:	41 89 34 87          	mov    %esi,(%r15,%rax,4)
   12ff3:	48 89 c6             	mov    %rax,%rsi
   12ff6:	48 83 c0 01          	add    $0x1,%rax
   12ffa:	48 39 ce             	cmp    %rcx,%rsi
   12ffd:	75 e1                	jne    12fe0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x15a0>
   12fff:	e9 c1 fe ff ff       	jmp    12ec5 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1485>
   13004:	48 8b 84 24 b8 00 00 	mov    0xb8(%rsp),%rax
   1300b:	00 
   1300c:	c5 f9 ef c0          	vpxor  %xmm0,%xmm0,%xmm0
   13010:	48 c7 84 24 f0 01 00 	movq   $0x0,0x1f0(%rsp)
   13017:	00 00 00 00 00 
   1301c:	c5 f9 7f 84 24 e0 01 	vmovdqa %xmm0,0x1e0(%rsp)
   13023:	00 00 
   13025:	8b 00                	mov    (%rax),%eax
   13027:	85 c0                	test   %eax,%eax
   13029:	0f 8e 42 ff ff ff    	jle    12f71 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1531>
   1302f:	48 c7 84 24 20 01 00 	movq   $0x0,0x120(%rsp)
   13036:	00 00 00 00 00 
   1303b:	48 c7 84 24 18 01 00 	movq   $0x0,0x118(%rsp)
   13042:	00 00 00 00 00 
   13047:	48 c7 84 24 a8 00 00 	movq   $0x0,0xa8(%rsp)
   1304e:	00 00 00 00 00 
   13053:	48 c7 84 24 48 01 00 	movq   $0x0,0x148(%rsp)
   1305a:	00 00 00 00 00 
   1305f:	e9 6c ee ff ff       	jmp    11ed0 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x490>
   13064:	4c 8b 9c 24 a0 00 00 	mov    0xa0(%rsp),%r11
   1306b:	00 
   1306c:	4c 8b 8c 24 98 00 00 	mov    0x98(%rsp),%r9
   13073:	00 
   13074:	89 f0                	mov    %esi,%eax
   13076:	e9 14 fd ff ff       	jmp    12d8f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x134f>
   1307b:	89 d9                	mov    %ebx,%ecx
   1307d:	31 c0                	xor    %eax,%eax
   1307f:	31 f6                	xor    %esi,%esi
   13081:	e9 8b fc ff ff       	jmp    12d11 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x12d1>
   13086:	4c 89 ac 24 b0 00 00 	mov    %r13,0xb0(%rsp)
   1308d:	00 
   1308e:	48 c7 84 24 08 01 00 	movq   $0x0,0x108(%rsp)
   13095:	00 00 00 00 00 
   1309a:	e9 5f ea ff ff       	jmp    11afe <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0xbe>
   1309f:	48 8b 84 24 48 01 00 	mov    0x148(%rsp),%rax
   130a6:	00 
   130a7:	48 89 d9             	mov    %rbx,%rcx
   130aa:	31 d2                	xor    %edx,%edx
   130ac:	e9 42 ed ff ff       	jmp    11df3 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x3b3>
   130b1:	c5 f8 77             	vzeroupper 
   130b4:	e9 78 fe ff ff       	jmp    12f31 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x14f1>
   130b9:	e8 d2 05 ff ff       	call   3690 <__stack_chk_fail@plt>
   130be:	48 8d 3d 9b 7f 01 00 	lea    0x17f9b(%rip),%rdi        # 2b060 <_fini+0x1040>
   130c5:	e8 96 04 ff ff       	call   3560 <std::__throw_length_error(char const*)@plt>
   130ca:	48 8d 3d 8f 7f 01 00 	lea    0x17f8f(%rip),%rdi        # 2b060 <_fini+0x1040>
   130d1:	e8 8a 04 ff ff       	call   3560 <std::__throw_length_error(char const*)@plt>
   130d6:	f3 0f 1e fa          	endbr64 
   130da:	49 89 c4             	mov    %rax,%r12
   130dd:	eb 12                	jmp    130f1 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16b1>
   130df:	f3 0f 1e fa          	endbr64 
   130e3:	49 89 c4             	mov    %rax,%r12
   130e6:	eb 1c                	jmp    13104 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16c4>
   130e8:	f3 0f 1e fa          	endbr64 
   130ec:	49 89 c4             	mov    %rax,%r12
   130ef:	eb 3e                	jmp    1312f <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16ef>
   130f1:	4c 89 ee             	mov    %r13,%rsi
   130f4:	c5 f8 77             	vzeroupper 
   130f7:	48 8b bc 24 18 01 00 	mov    0x118(%rsp),%rdi
   130fe:	00 
   130ff:	e8 5c 05 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   13104:	48 8b b4 24 b0 00 00 	mov    0xb0(%rsp),%rsi
   1310b:	00 
   1310c:	48 8b 84 24 08 01 00 	mov    0x108(%rsp),%rax
   13113:	00 
   13114:	48 29 c6             	sub    %rax,%rsi
   13117:	48 85 c0             	test   %rax,%rax
   1311a:	74 3d                	je     13159 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x1719>
   1311c:	48 89 c7             	mov    %rax,%rdi
   1311f:	c5 f8 77             	vzeroupper 
   13122:	e8 39 05 ff ff       	call   3660 <operator delete(void*, unsigned long)@plt>
   13127:	4c 89 e7             	mov    %r12,%rdi
   1312a:	e8 31 07 ff ff       	call   3860 <_Unwind_Resume@plt>
   1312f:	48 8d bc 24 e0 01 00 	lea    0x1e0(%rsp),%rdi
   13136:	00 
   13137:	c5 f8 77             	vzeroupper 
   1313a:	e8 51 03 ff ff       	call   3490 <std::vector<std::vector<Hit, std::allocator<Hit> >, std::allocator<std::vector<Hit, std::allocator<Hit> > > >::~vector()@plt>
   1313f:	48 8b b4 24 a8 00 00 	mov    0xa8(%rsp),%rsi
   13146:	00 
   13147:	48 8b 84 24 18 01 00 	mov    0x118(%rsp),%rax
   1314e:	00 
   1314f:	48 29 c6             	sub    %rax,%rsi
   13152:	48 85 c0             	test   %rax,%rax
   13155:	75 a0                	jne    130f7 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16b7>
   13157:	eb ab                	jmp    13104 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16c4>
   13159:	c5 f8 77             	vzeroupper 
   1315c:	eb c9                	jmp    13127 <int v3_dot512<16>(Packed&, float const*, int, int, int, float*, int*)+0x16e7>
   1315e:	66 90                	xchg   %ax,%ax
