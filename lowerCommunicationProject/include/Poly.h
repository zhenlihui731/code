#ifndef POLY_H
#define POLY_H

#include <iostream>
#include <NTL/ZZ.h>

using namespace NTL;
using namespace std;

class Poly
{
public:
    ZZ *m_data;
    long m_size;
    Poly(){m_data = new ZZ[5]; m_size = 5;}; //default method
    Poly(const long& size);  //generate a random poly with degree of size-1
    Poly(const Poly& poly);
    Poly(ZZ* data, const long& size);
    Poly(const long& size, const ZZ& value);//generate a random poly with degree of size-1 and all value is 'value'
    ~Poly();
    Poly& operator=(const Poly& poly);
    Poly operator*(const Poly& poly);
    ZZ& operator[](const long& index);
    const ZZ& operator[](const long& index)const;
    ZZ calculate(const ZZ& x)const;
    void print();
};

#endif