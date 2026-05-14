#include <cstdlib>
#include "../include/Client.h"

Client::Client()
{
    m_randomSeed = 1 + RandomBnd(1000);
    m_size = 5;
    m_data = new ZZ[m_size];
    for(int i = 0; i < m_size; i++)
    {
        m_data[i] = (1 + RandomBnd(100)) * ZZ(-1);
    }
    genPoly();
}

Client::Client(const long size)
{
    m_randomSeed = 1 + RandomBnd(100);
    m_size = size;
    m_data = new ZZ[size];
    for(int i = 0; i < size; i++)
    {
        m_data[i] = (1 + RandomBnd(100)) * ZZ(-1);
    }
    genPoly();
}

Client::Client(ZZ *data, const long &size)
{
    m_randomSeed = 1 + RandomBnd(100);
    m_size = size;
    m_data = new ZZ[size];
    for(int i = 0; i < size; i++)
    {
        m_data[i] = data[i];
    }
    m_poly = nullptr;
    genPoly();
}

Client::~Client()
{
    delete[] m_data;
    if(m_poly != nullptr)
    {
        delete m_poly;
    }
}

Client& Client::operator=(const Client& client)
{
    if(this->m_data != nullptr)
    {
        delete[] this->m_data;
        this->m_data = nullptr;
    }
    this->m_size = client.getSize();
    this->m_data = new ZZ[this->m_size];
    for(int i = 0; i < this->m_size; i++)
    {
        this->m_data[i] = client.getData()[i];
    }
    *this->m_poly = (*client.getPoly());
}

void Client::genPoly()
{
    ZZ *temp = new ZZ[2];
    temp[0] = ZZ(1);
    temp[1] = m_data[0] * ZZ(-1);
    Poly poly(temp, 2);
    delete[] temp;
    for(int i = 1; i < m_size; i++)
    {
        ZZ *temp1 = new ZZ[2];
        temp1[0] = ZZ(1);
        temp1[1] = m_data[i] * ZZ(-1);
        Poly poly1(temp1, 2);
        poly = poly * poly1;
        delete[] temp1;
    }
    m_poly = new Poly(poly);
}

long Client::PRF(long (*func)(const long&, const long&), const long& index) const
{
    return func(m_randomSeed, index);
}

void Client::printData()
{
    cout << "{";
    for(int i = 0; i < m_size; i++)
    {
        if(i == m_size - 1)
        {
            cout << m_data[i] << "}" << endl;
        }
        else
        {
            cout << m_data[i] << ",";
        }
    }
}

void Client::printPoly()
{
    m_poly->print();
}

long Client::getSize() const
{
    return this->m_size;
}

ZZ* Client::getData() const
{
    return this->m_data;
}

Poly* Client::getPoly() const
{
    return this->m_poly;
}
