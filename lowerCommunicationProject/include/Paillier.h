#ifndef PAILLIER_H
#define PAILLIER_H

#include <iostream>
#include <ctime>
#include <NTL/ZZ.h>

using namespace std;
using namespace NTL;

// L函数
ZZ L_function(const ZZ &x, const ZZ &n);

/* 密钥生成函数
 *
 * 参数：
 *  p：大质数
 *  q：大质数
 *  n = p * q
 *  phi = (p - 1) * (q - 1)
 *  lambda = lcm(p - 1, q - 1) = (p - 1) * (q - 1) / gcd(p - 1, q - 1)
 *  g = n + 1
 *  lamdaInverse = lambda^{-1} mod n^2
 *  k : 大质数的位数
 */
void keyGeneration(ZZ &p, ZZ &q, ZZ &n, ZZ &phi, ZZ &lambda, ZZ &g, ZZ &lambdaInverse, const long &k);

/* 加密函数
 *
 * 参数：
 *  m ：需要加密的明文消息
 *  (n, g) ：公钥
 *
 * 返回值：
 *  加密后得到的密文
 */
ZZ encrypt(const ZZ &m, const ZZ &n, const ZZ &g);

/* 解密函数
 * 
 * 参数：
 *  c：密文
 *  (lambda，lamdaInverse)： 私钥
 */
ZZ decrypt(const ZZ &c, const ZZ &n, const ZZ &lambda, const ZZ &lambdaInverse);

void homomorphicAdd(ZZ &c_sum, const ZZ &c1, const ZZ &c2, const ZZ &n);

void homomorphicMul(ZZ &c_mul, const ZZ &c, const ZZ &m, const ZZ &n);

#endif
