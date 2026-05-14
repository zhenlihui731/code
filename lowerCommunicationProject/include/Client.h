#ifndef CLIENT_H
#define CLIENT_H

#include <iostream>
#include <vector>
#include <NTL/ZZ.h>
#include <NTL/RR.h>
#include "Paillier.h"
#include "Poly.h"

using namespace std;
using namespace NTL;

class Client
{
private:
    ZZ* m_data;
    Poly *m_poly;
    long m_randomSeed;
    long m_size;
    void genPoly();

public:
    Client();
    Client(const long size);
    Client(ZZ *data, const long &size);
    ~Client();
    Client& operator=(const Client& client);
    void printData();
    void printPoly();
    long getSize() const;
    ZZ* getData() const;
    Poly* getPoly() const;
    long PRF(long (*func)(const long&, const long&), const long& index) const;
};

#endif